"""Persistent chat-memory storage used by memory retrieval."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class ChatMessage:
    role: str
    content: str
    created_at: str


def _create_client(api_key: str):
    from openai import OpenAI

    return OpenAI(api_key=api_key)


def _embed_text(*, text: str, model: str, api_key: str) -> list[float]:
    client = _create_client(api_key)
    response = client.embeddings.create(model=model, input=[text])
    return response.data[0].embedding


def init_chat_memory(db_path: Path) -> None:
    """Initialize the canonical chat_memory table and migrate old schemas."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                embedding TEXT,
                created_at TEXT NOT NULL
            )
            """
        )

        # Compatibility migration from the older chat_messages table.
        # We keep this lightweight and idempotent; duplicates are acceptable for
        # legacy migrations because retrieval is similarity-based.
        table_exists = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type='table' AND name='chat_messages'
            """
        ).fetchone()
        if table_exists:
            conn.execute(
                """
                INSERT INTO chat_memory (role, content, embedding, created_at)
                SELECT role, content, embedding, created_at
                FROM chat_messages
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM chat_memory cm
                    WHERE cm.role = chat_messages.role
                    AND cm.content = chat_messages.content
                    AND cm.created_at = chat_messages.created_at
                )
                """
            )

        conn.commit()
    finally:
        conn.close()


def add_chat_message(
    *,
    db_path: Path,
    role: str,
    content: str,
    embedding: list[float] | None = None,
    embed_model: str | None = None,
    api_key: str | None = None,
) -> None:
    """Insert a message and optional embedding into chat memory."""
    init_chat_memory(db_path)

    resolved_embedding = embedding
    if resolved_embedding is None and embed_model and api_key:
        try:
            resolved_embedding = _embed_text(text=content, model=embed_model, api_key=api_key)
        except Exception:
            # Memory storage should not hard-fail the user request.
            resolved_embedding = None

    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            INSERT INTO chat_memory(role, content, embedding, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                role,
                content,
                json.dumps(resolved_embedding) if resolved_embedding else None,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def latest_messages(*, db_path: Path, limit: int = 12) -> list[ChatMessage]:
    init_chat_memory(db_path)
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute(
            """
            SELECT role, content, created_at
            FROM chat_memory
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    finally:
        conn.close()

    return [
        ChatMessage(role=role, content=content, created_at=created_at)
        for role, content, created_at in reversed(rows)
    ]

