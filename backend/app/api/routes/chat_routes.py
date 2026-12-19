
import asyncio
import base64
import json
import os
import tempfile
import time
import traceback
from fastapi import Form
import websockets
from fastapi import (
    APIRouter, HTTPException, Request, UploadFile, File, Response,
    WebSocket, WebSocketDisconnect
)

from app.core.config import settings
from app.schemas.chat_schema import ChatRequest, ChatResponse, AudioChatResponse, TTSRequest

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/ask", response_model=ChatResponse)
def ask_question(chat_request: ChatRequest, request: Request):
    service = request.app.state.chat_service

    try:
        return service.ask_question(
            question=chat_request.question,
            thread_id=chat_request.thread_id
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the answer."
        )


@router.post("/ask-audio", response_model=AudioChatResponse)
async def ask_audio_question(
    request: Request,
    audio: UploadFile = File(...),
    thread_id: str = Form(...)
):
    stt_service = request.app.state.speech_to_text
    chat_service = request.app.state.chat_service

    temp_audio_path = None

    try:
        # Validate audio upload
        if not audio.filename:
            raise HTTPException(
                status_code=400,
                detail="No audio file was provided."
            )

        # Save uploaded audio temporarily
        suffix = os.path.splitext(audio.filename)[1] or ".tmp"

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_audio:
            temp_audio_path = temp_audio.name
            content = await audio.read()
            temp_audio.write(content)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded audio file is empty."
            )

        total_start_time = time.perf_counter()

        # Convert audio into text
        start_time = time.perf_counter()
        transcription = stt_service.transcribe(temp_audio_path)
        transcription_time = time.perf_counter() - start_time

        if not transcription:
            raise HTTPException(
                status_code=400,
                detail="Could not recognize speech in the audio."
            )

        # Send recognized question to existing RAG service
        rag_response = chat_service.ask_question(
            question=transcription,
            thread_id=thread_id
        )
        total_processing_time = time.perf_counter() - total_start_time

        return {
            "transcription": transcription,
            "transcription_time": round(transcription_time, 2),
            "total_processing_time": round(total_processing_time, 2),
            "answer": rag_response["answer"],
            "sources": rag_response["sources"],
            "thread_id": rag_response["thread_id"]
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the audio question."
        )

    finally:
        # Delete temporary audio file
        if temp_audio_path and os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)

        await audio.close()

@router.post("/tts")
def generate_speech(
    tts_request: TTSRequest,
    request: Request
):
    tts_service = request.app.state.text_to_speech

    try:
        audio_bytes = tts_service.synthesize(
            text=tts_request.text,
            language_code=tts_request.language_code
        )

        return Response(
            content=audio_bytes,
            media_type="audio/wav",
            headers={
                "Content-Disposition": "inline; filename=answer.wav"
            }
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating speech."
        )

SARVAM_STT_WS = "wss://api.sarvam.ai/speech-to-text-realtime/ws"


@router.websocket("/stt-stream")
async def stt_stream(ws: WebSocket, language_code: str = "en-IN"):
    await ws.accept()

    key = os.getenv("SARVAM_API_KEY")
    if not key:
        await ws.send_text(json.dumps(
            {"event": "error", "message": "SARVAM_API_KEY is not set"}))
        await ws.close()
        return

    url = (
        f"{SARVAM_STT_WS}?language_code={language_code}"
        "&model=saaras:v4&sample_rate=16000&encoding=linear16"
    )

    try:
        async with websockets.connect(
            url, additional_headers={"Api-Subscription-Key": key}
        ) as sarvam:

            async def browser_to_sarvam():
                try:
                    while True:
                        pcm = await ws.receive_bytes()
                        await sarvam.send(json.dumps({
                            "event": "audio_input",
                            "audio": base64.b64encode(pcm).decode(),
                        }))
                except (WebSocketDisconnect, RuntimeError):
                    pass

            async def sarvam_to_browser():
                async for message in sarvam:
                    if isinstance(message, bytes):
                        message = message.decode()
                    await ws.send_text(message)

            tasks = [
                asyncio.create_task(browser_to_sarvam()),
                asyncio.create_task(sarvam_to_browser()),
            ]
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for task in tasks:
                task.cancel()

    except Exception as error:
        try:
            await ws.send_text(json.dumps(
                {"event": "error", "message": str(error)}))
        except Exception:
            pass
    finally:
        try:
            await ws.close()
        except Exception:
            pass