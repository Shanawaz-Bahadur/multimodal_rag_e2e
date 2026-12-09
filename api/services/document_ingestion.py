from pathlib import Path
from src.splitters import splitting_doc
from src.chunk_separator import split_docs
from src.summarizer_engine import (
    get_text_summary, get_table_summary, get_image_summary
)
from src.vector_store import add_to_retriever

# PDF extraction and multimodal indexing.

def ingest_pdf(file_path: str, document_id: str, filename: str) -> dict:
    """
    Parse one PDF, generate text/table/image summaries, and index them.
    This is synchronous in Phase 3; a worker queue is a later phase.
    """
    path = Path(file_path).resolve()
    if not path.is_file() or path.suffix.lower() != ".pdf":
        raise ValueError("A valid PDF file is required.")

    elements = splitting_doc(str(path))
    text_docs, table_docs, image_docs = split_docs(
        elements,
        source_path=str(path),
        document_id=document_id,
        filename=filename,
    )

    if not (text_docs or table_docs or image_docs):
        raise ValueError("No extractable text, tables, or images were found in the PDF.")

    text_summaries = get_text_summary(text_docs) if text_docs else []
    table_summaries = get_table_summary(table_docs) if table_docs else []
    image_summaries = get_image_summary(image_docs) if image_docs else []

    add_to_retriever(text_docs, text_summaries, "text", document_id=document_id)
    add_to_retriever(table_docs, table_summaries, "table", document_id=document_id)
    add_to_retriever(image_docs, image_summaries, "image", document_id=document_id)

    return {
        "document_id": document_id,
        "filename": filename,
        "text_elements": len(text_docs),
        "table_elements": len(table_docs),
        "image_elements": len(image_docs),
        "indexed_elements": len(text_docs) + len(table_docs) + len(image_docs),
    }
