
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    google_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    chunk_size: int = 1000
    chunk_overlap: int = 200
    retrieval_k: int = 4

    chroma_collection: str = "document_qa"
    chroma_directory: Path = PROJECT_ROOT / "chroma_db"

    upload_directory: Path = PROJECT_ROOT / "backend" / "storage" / "uploads"
    database_path: Path = PROJECT_ROOT / "backend" / "storage" / "documents.db"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

settings.upload_directory.mkdir(parents=True, exist_ok=True)
settings.chroma_directory.mkdir(parents=True, exist_ok=True)
settings.database_path.parent.mkdir(parents=True, exist_ok=True)
