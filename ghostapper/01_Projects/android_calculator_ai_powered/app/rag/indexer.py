from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from openai import OpenAI


EXCLUDE_DIRS_DEFAULT = {".git", ".venv", "__pycache__"}
INCLUDE_EXTS_DEFAULT = {".py", ".md", ".html", ".css", ".js", ".txt"}
MAX_FILE_SIZE_BYTES = 2_000_000


@dataclass
class RagChunk:
    path: str
    start_line: int
    end_line: int
    content: str
    embedding: list[float]


class RagIndex:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self):
        import sqlite3

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rag_chunks (
                    id INTEGER PRIMARY KEY,
                    path TEXT NOT NULL,
                    start_line INTEGER NOT NULL,
                    end_line INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def clear(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM rag_chunks")

    def insert_chunks(self, chunks: Iterable[RagChunk]) -> int:
        now = datetime.utcnow().isoformat()
        with self._connect() as conn:
            count = 0
            for chunk in chunks:
                conn.execute(
                    """
                    INSERT INTO rag_chunks (path, start_line, end_line, content, embedding, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        chunk.path,
                        chunk.start_line,
                        chunk.end_line,
                        chunk.content,
                        json.dumps(chunk.embedding),
                        now,
                    ),
                )
                count += 1
            return count

    def list_chunks(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, path, start_line, end_line, content, embedding FROM rag_chunks"
            ).fetchall()
            return [dict(row) for row in rows]

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS count FROM rag_chunks").fetchone()
            return int(row["count"])


def _iter_files(
    root: Path,
    *,
    exclude_dirs: set[str],
    include_exts: set[str],
) -> Iterable[Path]:
    for path in root.rglob("*"):
        if path.is_symlink():
            continue
        if path.is_dir() and path.name in exclude_dirs:
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() not in include_exts:
            continue
        if any(part in exclude_dirs for part in path.parts):
            continue
        try:
            if path.stat().st_size > MAX_FILE_SIZE_BYTES:
                continue
        except OSError:
            continue
        yield path


def _chunk_text(text: str, max_chars: int = 1200, overlap: int = 200) -> list[tuple[int, int, str]]:
    lines = text.splitlines()
    chunks = []
    start = 0
    while start < len(lines):
        current = []
        length = 0
        idx = start
        while idx < len(lines) and length + len(lines[idx]) + 1 <= max_chars:
            current.append(lines[idx])
            length += len(lines[idx]) + 1
            idx += 1
        if not current:
            current.append(lines[idx])
            idx += 1
        end = idx
        chunk_text = "\n".join(current)
        chunks.append((start + 1, end, chunk_text))
        if end >= len(lines):
            break
        step_back = max(1, overlap // max(1, len(lines[end - 1])))
        next_start = max(0, end - step_back)
        if next_start <= start:
            next_start = start + 1
        start = next_start
    return chunks


def _embed_texts(client: OpenAI, model: str, texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(model=model, input=texts)
    return [item.embedding for item in response.data]


def build_index(
    *,
    root: Path,
    db_path: Path,
    embed_model: str,
    client: OpenAI,
    exclude_dirs: set[str] | None = None,
    include_exts: set[str] | None = None,
) -> int:
    if client is None:
        raise ValueError("Embedding client unavailable.")

    rag_index = RagIndex(db_path)
    rag_index.clear()

    exclude_dirs = exclude_dirs or EXCLUDE_DIRS_DEFAULT
    include_exts = include_exts or INCLUDE_EXTS_DEFAULT

    all_files = _iter_files(root, exclude_dirs=exclude_dirs, include_exts=include_exts)
    batch_texts: list[str] = []
    batch_meta: list[tuple[str, int, int]] = []
    inserted = 0

    def flush_batch() -> None:
        nonlocal batch_texts, batch_meta, inserted
        if not batch_texts:
            return
        embeddings = _embed_texts(client, embed_model, batch_texts)
        chunks: list[RagChunk] = []
        for (path, start_line, end_line), emb, content in zip(batch_meta, embeddings, batch_texts):
            chunks.append(
                RagChunk(
                    path=path,
                    start_line=start_line,
                    end_line=end_line,
                    content=content,
                    embedding=emb,
                )
            )
        inserted += rag_index.insert_chunks(chunks)
        batch_texts = []
        batch_meta = []

    for file_path in all_files:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        if file_path.is_absolute():
            try:
                relative_path = str(file_path.relative_to(root))
            except ValueError:
                relative_path = str(file_path)
        else:
            relative_path = str(file_path)
        for start_line, end_line, content in _chunk_text(text):
            batch_texts.append(content)
            batch_meta.append((relative_path, start_line, end_line))
            if len(batch_texts) >= 16:
                flush_batch()
    flush_batch()

    return inserted
