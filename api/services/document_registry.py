import sqlite3
from pathlib import Path
from datetime import datetime, timezone

# SQLite document registry.

ROOT = Path(__file__).resolve().parents[2]
STORAGE_DIR = ROOT / "storage"
DB_PATH = STORAGE_DIR / "documents.db"


def _connect():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_registry():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                stored_path TEXT NOT NULL,
                status TEXT NOT NULL,
                error_message TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)


def create_document(document_id: str, filename: str, stored_path: str):
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO documents
            (document_id, filename, stored_path, status, created_at, updated_at)
            VALUES (?, ?, ?, 'uploaded', ?, ?)
        """,
            (document_id, filename, stored_path, now, now),
        )


def update_status(document_id: str, status: str, error_message: str | None = None):
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            UPDATE documents
            SET status = ?, error_message = ?, updated_at = ?
            WHERE document_id = ?
        """,
            (status, error_message, now, document_id),
        )


def get_document(document_id: str):
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM documents WHERE document_id = ?", (document_id,)
        ).fetchone()
    return dict(row) if row else None


def list_documents():
    with _connect() as conn:
        rows = conn.execute("""
            SELECT document_id, filename, status, error_message, created_at, updated_at
            FROM documents ORDER BY created_at DESC
        """).fetchall()
    return [dict(row) for row in rows]
