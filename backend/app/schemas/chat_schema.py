
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


class DocumentSource(BaseModel):
    filename: str
    page: int


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[DocumentSource]
