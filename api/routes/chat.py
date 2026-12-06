import logging
from fastapi import APIRouter, HTTPException
from api.schemas import ChatRequest, ChatResponse, SourceResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    # Lazy import keeps API docs and health routes available before
    # model/vector-store configuration is complete.
    try:
        from src.pipeline import ask_rag

        result = ask_rag(request.question)
        if not isinstance(result, dict) or not isinstance(result.get("answer"), str):
            raise TypeError("RAG pipeline must return an answer string and sources.")
        normalized = []
        for index, source in enumerate(result.get("sources", []), start=1):
            if isinstance(source, dict):
                normalized.append(
                    SourceResponse(
                        source_id=str(source.get("source_id", f"Source {index}")),
                        content_type=str(source.get("content_type", "text")),
                        filename=str(source.get("filename", "Unknown")),
                        page_number=source.get("page_number"),
                    )
                )
        return ChatResponse(answer=result["answer"], sources=normalized)
    except Exception:
        logger.exception("RAG chat request failed")
        raise HTTPException(
            status_code=500,
            detail="The RAG request could not be completed. Check backend logs.",
        ) from None
