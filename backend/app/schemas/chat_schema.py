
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

class AudioChatResponse(BaseModel):
    transcription: str
    transcription_time: float
    total_processing_time: float
    answer: str
    sources: list[DocumentSource]

class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language_code: str = Field(default="en-IN")