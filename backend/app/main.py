
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from langgraph.checkpoint.sqlite import SqliteSaver

from app.api.routes import document_routes, chat_routes

from app.infrastructure.pdf_processor import PDFProcessor
from app.infrastructure.chroma_store import ChromaVectorStore
from app.infrastructure.gemini_provider import GeminiProvider
from app.infrastructure.speech_to_text import SpeechToText
from app.infrastructure.text_to_speech import TextToSpeech

from app.repositories.document_repository import DocumentRepository

from app.services.document_service import DocumentService
from app.services.chat_service import ChatService
from app.services.chat_graph import build_chat_graph


# -------------------- DATABASE --------------------

DATABASE_PATH = (
    Path(__file__).resolve().parents[2]
    / "backend"
    / "storage"
    / "chat_memory.db"
)


# -------------------- INFRASTRUCTURE --------------------

document_processor = PDFProcessor()
vector_store = ChromaVectorStore()
llm_provider = GeminiProvider()
speech_to_text = SpeechToText()
text_to_speech = TextToSpeech()

document_repository = DocumentRepository()


# -------------------- DOCUMENT SERVICE --------------------

document_service = DocumentService(
    processor=document_processor,
    vector_store=vector_store,
    repository=document_repository
)


# -------------------- APPLICATION LIFESPAN --------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with SqliteSaver.from_conn_string(
        str(DATABASE_PATH)
    ) as checkpointer:

        checkpointer.setup()

        chat_graph = build_chat_graph(
            vector_store=vector_store,
            llm_provider=llm_provider,
            repository=document_repository,
            checkpointer=checkpointer
        )

        app.state.chat_service = ChatService(
            chat_graph=chat_graph
        )

        yield


# -------------------- FASTAPI APPLICATION --------------------

app = FastAPI(
    title="Document Q&A Assistant API",
    description="Upload PDF documents and ask questions using AI.",
    version="1.0.0",
    lifespan=lifespan
)


# -------------------- CORS --------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# -------------------- APPLICATION STATE --------------------

app.state.document_service = document_service
app.state.speech_to_text = speech_to_text
app.state.text_to_speech = text_to_speech


# -------------------- ROUTES --------------------

app.include_router(
    document_routes.router,
    prefix="/api/v1"
)

app.include_router(
    chat_routes.router,
    prefix="/api/v1"
)


@app.get("/")
def root():
    return {
        "message": "Document Q&A Assistant API is running."
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
