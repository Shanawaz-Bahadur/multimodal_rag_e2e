import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from api.schemas import DocumentListResponse, DocumentResponse, UploadResponse
from api.services.document_ingestion import ingest_pdf
from api.services.document_registry import (
    create_document,
    get_document,
    list_documents,
    update_status,
    initialize_registry,
)

# upload, list and status endpoints.

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["Documents"])

ROOT = Path(__file__).resolve().parents[2]
UPLOAD_DIR = ROOT / "storage" / "uploads"
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
initialize_registry()


@router.post(
    "/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED
)
def upload_document(file: UploadFile = File(...)):
    original_name = Path(file.filename or "upload.pdf").name
    if Path(original_name).suffix.lower() != ".pdf":
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    document_id = str(uuid.uuid4())
    destination = UPLOAD_DIR / f"{document_id}.pdf"

    registered = False
    try:
        total = 0
        with destination.open("wb") as output:
            while True:
                chunk = file.file.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413, detail="PDF exceeds the 20 MB upload limit."
                    )
                output.write(chunk)

        if total == 0:
            raise HTTPException(status_code=400, detail="The uploaded file is empty.")

        # Basic signature check. Full PDF parsing is performed by Unstructured.
        with destination.open("rb") as uploaded:
            if not uploaded.read(5).startswith(b"%PDF-"):
                raise HTTPException(
                    status_code=415, detail="The uploaded file is not a valid PDF."
                )

        create_document(document_id, original_name, str(destination))
        registered = True
        update_status(document_id, "processing")

        try:
            metrics = ingest_pdf(str(destination), document_id, original_name)
            update_status(document_id, "completed")
        except Exception:
            logger.exception(
                "Document ingestion failed for document_id=%s", document_id
            )
            update_status(
                document_id, "failed", "Ingestion failed. Check backend logs."
            )
            raise HTTPException(
                status_code=500,
                detail=f"Document ingestion failed for document_id {document_id}. Check backend logs.",
            ) from None

        return UploadResponse(
            document_id=document_id,
            filename=original_name,
            status="completed",
            message="PDF uploaded and indexed successfully.",
            metrics=metrics,
        )
    except HTTPException:
        if not registered:
            destination.unlink(missing_ok=True)
        raise
    except Exception:
        if not registered:
            destination.unlink(missing_ok=True)
        logger.exception("Upload failed")
        raise HTTPException(
            status_code=500, detail="Upload could not be completed."
        ) from None
    finally:
        file.file.close()


@router.get("", response_model=DocumentListResponse)
def get_documents():
    return DocumentListResponse(documents=list_documents())


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document_status(document_id: str):
    record = get_document(document_id)

    if not record:
        raise HTTPException(status_code=404, detail="Document not found.")

    # Never expose internal server filesystem paths.
    record.pop("stored_path", None)

    return DocumentResponse(**record)
