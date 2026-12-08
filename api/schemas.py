from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=10000)


class SourceResponse(BaseModel):
    source_id: str
    content_type: str = "text"
    filename: str = "Unknown"
    page_number: int | str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceResponse] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    service: str


class IngestionMetrics(BaseModel):
    text_elements: int = 0
    table_elements: int = 0
    image_elements: int = 0
    indexed_elements: int = 0


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    status: Literal["completed"]
    message: str
    metrics: IngestionMetrics


class DocumentItem(BaseModel):
    document_id: str
    filename: str
    status: str
    error_message: str | None = None
    created_at: str
    updated_at: str


class DocumentListResponse(BaseModel):
    documents: list[DocumentItem] = Field(default_factory=list)


class DocumentResponse(DocumentItem):
    stored_path: str
