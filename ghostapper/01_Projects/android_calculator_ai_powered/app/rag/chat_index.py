from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


@dataclass
class ChatMemoryRecord:
    role: str
    content: str
    embedding: list[float]
    created_at: str


class ChatMemoryIndex:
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
                CREATE TABLE IF NOT EXISTS chat_memory (
                    id INTEGER PRIMARY KEY,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def insert_records(self, records: Iterable[ChatMemoryRecord]) -> int:
        with self._connect() as conn:
            count = 0
            for record in records:
                conn.execute(
                    """
                    INSERT INTO chat_memory (role, content, embedding, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        record.role,
                        record.content,
                        json.dumps(record.embedding),
                        record.created_at,
                    ),
                )
                count += 1
            return count

    def list_records_since(self, since_iso: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, role, content, embedding, created_at
                FROM chat_memory
                WHERE created_at >= ?
                ORDER BY created_at DESC
                """,
                (since_iso,),
            ).fetchall()
            return [dict(row) for row in rows]

    def list_recent(self, limit: int = 10) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, role, content, embedding, created_at
                FROM chat_memory
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS count FROM chat_memory").fetchone()
            return int(row["count"])
