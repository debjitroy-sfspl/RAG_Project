
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    created_at: datetime | str
    model_config = ConfigDict(from_attributes=True)


class DocumentUploadResponse(BaseModel):
    message: str
    document: DocumentResponse
    chunks_created: int


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
