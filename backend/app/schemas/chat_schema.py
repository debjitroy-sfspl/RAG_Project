
from pydantic import BaseModel, Field
from uuid import uuid4


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    thread_id: str = Field(default_factory=lambda: str(uuid4()))

class DocumentSource(BaseModel):
    filename: str
    page: int


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[DocumentSource]
    thread_id: str

class AudioChatResponse(BaseModel):
    transcription: str
    transcription_time: float
    total_processing_time: float
    answer: str
    sources: list[DocumentSource]
    thread_id: str

class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language_code: str = Field(default="en-IN")