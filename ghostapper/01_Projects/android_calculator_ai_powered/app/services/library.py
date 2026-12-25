from __future__ import annotations

import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from app.services.parsing.pdf_parser import PdfTextError, extract_pdf_text


@dataclass
class LibraryResource:
    id: int
    title: str
    file_name: str
    file_type: str
    raw_path: str
    text_path: str
    uploaded_at: str


class LibraryStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS library_resources (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    raw_path TEXT NOT NULL,
                    text_path TEXT NOT NULL,
                    uploaded_at TEXT NOT NULL
                )
                """
            )

    def add_resource(
        self,
        *,
        title: str,
        file_name: str,
        file_type: str,
        raw_path: Path,
        text_path: Path,
    ) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO library_resources (title, file_name, file_type, raw_path, text_path, uploaded_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    file_name,
                    file_type,
                    str(raw_path),
                    str(text_path),
                    datetime.utcnow().isoformat(),
                ),
            )
            return int(cursor.lastrowid)

    def list_resources(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, file_name, file_type, raw_path, text_path, uploaded_at
                FROM library_resources
                ORDER BY uploaded_at DESC
                """
            ).fetchall()
            return [dict(row) for row in rows]

    def get_resource(self, resource_id: int) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, title, file_name, file_type, raw_path, text_path, uploaded_at
                FROM library_resources
                WHERE id = ?
                """,
                (resource_id,),
            ).fetchone()
            return dict(row) if row else None

    def delete_resource(self, resource_id: int) -> dict | None:
        resource = self.get_resource(resource_id)
        if resource is None:
            return None
        with self._connect() as conn:
            conn.execute("DELETE FROM library_resources WHERE id = ?", (resource_id,))
        return resource


def _safe_suffix(name: str) -> str:
    lowered = name.lower()
    if lowered.endswith(".pdf"):
        return ".pdf"
    if lowered.endswith(".txt"):
        return ".txt"
    if lowered.endswith(".md"):
        return ".md"
    return ""


def ingest_resource(
    *,
    store: LibraryStore,
    raw_dir: Path,
    text_dir: Path,
    file_name: str,
    file_bytes: bytes,
    title: str | None = None,
) -> dict:
    suffix = _safe_suffix(file_name)
    if not suffix:
        raise ValueError("Only PDF, TXT, and MD files are supported.")

    raw_dir.mkdir(parents=True, exist_ok=True)
    text_dir.mkdir(parents=True, exist_ok=True)

    stem = Path(file_name).stem
    token = uuid.uuid4().hex
    safe_title = title.strip() if title and title.strip() else stem

    raw_path = raw_dir / f"{token}_{stem}{suffix}"
    raw_path.write_bytes(file_bytes)

    text_content = ""
    if suffix == ".pdf":
        try:
            text_content = extract_pdf_text(raw_path)
        except PdfTextError as exc:
            raw_path.unlink(missing_ok=True)
            raise ValueError(str(exc)) from exc
    else:
        text_content = file_bytes.decode("utf-8", errors="ignore")

    if not text_content.strip():
        raw_path.unlink(missing_ok=True)
        raise ValueError("Uploaded file produced empty text.")

    text_path = text_dir / f"{token}_{stem}.txt"
    text_path.write_text(text_content, encoding="utf-8")

    resource_id = store.add_resource(
        title=safe_title,
        file_name=file_name,
        file_type=suffix.replace(".", ""),
        raw_path=raw_path,
        text_path=text_path,
    )

    return {
        "resource_id": resource_id,
        "title": safe_title,
        "raw_path": str(raw_path),
        "text_path": str(text_path),
    }
