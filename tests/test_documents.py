import pytest
from fastapi.testclient import TestClient
import uuid
from api.main import app
from api.routes import documents as documents_route
from api.services import document_registry


@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Give every test an isolated upload directory and SQLite database.
    No real PDFs, Groq requests or Qdrant operations are required.
    """

    upload_dir = tmp_path / "uploads"
    storage_dir = tmp_path / "storage"

    monkeypatch.setattr(documents_route, "UPLOAD_DIR", upload_dir)

    monkeypatch.setattr(document_registry, "STORAGE_DIR", storage_dir)

    monkeypatch.setattr(document_registry, "DB_PATH", storage_dir / "documents.db")

    document_registry.initialize_registry()

    return TestClient(app)


def mock_ingestion(file_path, document_id, filename):
    """Simulate successful ingestion without external services."""

    return {
        "document_id": document_id,
        "filename": filename,
        "text_elements": 10,
        "table_elements": 2,
        "image_elements": 1,
        "indexed_elements": 13,
    }


def test_successful_pdf_upload(client, monkeypatch):
    monkeypatch.setattr(documents_route, "ingest_pdf", mock_ingestion)

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": ("sample.pdf", b"%PDF-1.7\nSample PDF content", "application/pdf")
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["filename"] == "sample.pdf"
    assert data["status"] == "completed"
    assert data["metrics"]["indexed_elements"] == 13
    assert data["document_id"]


def test_reject_non_pdf_file(client):
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("sample.txt", b"Some text content", "text/plain")},
    )

    assert response.status_code == 415


def test_reject_invalid_pdf_signature(client):
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("fake.pdf", b"This is not a PDF", "application/pdf")},
    )

    assert response.status_code == 415


def test_reject_empty_file(client):
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )

    assert response.status_code == 400


def test_reject_file_over_20_mb(client):
    large_content = b"%PDF-1.7\n" + b"A" * (20 * 1024 * 1024) + b"B"

    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("large.pdf", large_content, "application/pdf")},
    )

    assert response.status_code == 413



import uuid

def test_failed_ingestion_updates_document_status(
    client,
    monkeypatch
):
    def failing_ingestion(file_path, document_id, filename):
        raise RuntimeError("Simulated ingestion failure")

    expected_document_id = str(uuid.uuid4())

    monkeypatch.setattr(
        documents_route.uuid,
        "uuid4",
        lambda: expected_document_id
    )

    monkeypatch.setattr(
        documents_route,
        "ingest_pdf",
        failing_ingestion
    )

    upload_response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "failure.pdf",
                b"%PDF-1.7\nSample PDF content",
                "application/pdf"
            )
        }
    )

    assert upload_response.status_code == 500

    status_response = client.get(
        f"/api/v1/documents/{expected_document_id}"
    )

    assert status_response.status_code == 200
    assert status_response.json()["status"] == "failed"


def test_list_documents(client, monkeypatch):
    monkeypatch.setattr(documents_route, "ingest_pdf", mock_ingestion)

    client.post(
        "/api/v1/documents/upload",
        files={
            "file": ("sample.pdf", b"%PDF-1.7\nSample PDF content", "application/pdf")
        },
    )

    response = client.get("/api/v1/documents")

    assert response.status_code == 200
    assert len(response.json()["documents"]) == 1
    assert response.json()["documents"][0]["filename"] == "sample.pdf"


def test_document_status_does_not_expose_stored_path(client, monkeypatch):
    monkeypatch.setattr(documents_route, "ingest_pdf", mock_ingestion)

    upload_response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": ("sample.pdf", b"%PDF-1.7\nSample PDF content", "application/pdf")
        },
    )

    document_id = upload_response.json()["document_id"]

    response = client.get(f"/api/v1/documents/{document_id}")

    assert response.status_code == 200
    assert "stored_path" not in response.json()


def test_unknown_document_returns_404(client):
    response = client.get("/api/v1/documents/unknown-document-id")

    assert response.status_code == 404
