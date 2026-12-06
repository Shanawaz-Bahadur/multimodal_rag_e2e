from pydantic import BaseModel, Field, ConfigDict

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
