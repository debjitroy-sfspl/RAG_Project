
from fastapi import APIRouter, HTTPException, Request

from app.schemas.chat_schema import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/ask", response_model=ChatResponse)
def ask_question(chat_request: ChatRequest, request: Request):
    service = request.app.state.chat_service

    try:
        return service.ask_question(
            question=chat_request.question
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the answer."
        )
