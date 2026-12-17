
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import document_routes, chat_routes

from app.infrastructure.pdf_processor import PDFProcessor
from app.infrastructure.chroma_store import ChromaVectorStore
from app.infrastructure.gemini_provider import GeminiProvider

from app.repositories.document_repository import DocumentRepository

from app.services.document_service import DocumentService
from app.services.chat_service import ChatService


app = FastAPI(
    title="Document Q&A Assistant API",
    description="Upload PDF documents and ask questions using AI.",
    version="1.0.0"
)


# CORS configuration for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Initialize infrastructure implementations
document_processor = PDFProcessor()
vector_store = ChromaVectorStore()
llm_provider = GeminiProvider()

# Initialize repository
document_repository = DocumentRepository()


# Inject dependencies into services
app.state.document_service = DocumentService(
    processor=document_processor,
    vector_store=vector_store,
    repository=document_repository
)

app.state.chat_service = ChatService(
    vector_store=vector_store,
    llm_provider=llm_provider,
    repository=document_repository
)


# Register API routes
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
