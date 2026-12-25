"""Knowledge-gap capture store for unresolved citation questions."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


@dataclass
class KnowledgeGap:
    id: int
    question: str
    suggested_sources: list[str]
    status: str
    created_at: str


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_knowledge_gaps(db_path: Path) -> None:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS knowledge_gaps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                suggested_sources TEXT NOT NULL,
                status TEXT NOT NULL,
                note_path TEXT,
                created_at TEXT NOT NULL,
                resolved_at TEXT
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_pending_gap(*, db_path: Path, question: str, suggested_sources: list[str]) -> int:
    init_knowledge_gaps(db_path)
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.execute(
            """
            INSERT INTO knowledge_gaps(question, suggested_sources, status, created_at)
            VALUES (?, ?, 'pending', ?)
            """,
            (question, json.dumps(suggested_sources), _utc_now_iso()),
        )
        conn.commit()
        return int(cursor.lastrowid)
    finally:
        conn.close()


def latest_pending_gap(*, db_path: Path, max_age_hours: int = 24) -> KnowledgeGap | None:
    init_knowledge_gaps(db_path)
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=max_age_hours)).isoformat()
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute(
            """
            SELECT id, question, suggested_sources, status, created_at
            FROM knowledge_gaps
            WHERE status='pending' AND created_at >= ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (cutoff,),
        ).fetchone()
    finally:
        conn.close()

    if not row:
        return None
    try:
        sources = json.loads(row[2]) if row[2] else []
    except json.JSONDecodeError:
        sources = []
    return KnowledgeGap(
        id=int(row[0]),
        question=str(row[1]),
        suggested_sources=sources,
        status=str(row[3]),
        created_at=str(row[4]),
    )


def resolve_gap(*, db_path: Path, gap_id: int, note_path: str) -> None:
    init_knowledge_gaps(db_path)
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            UPDATE knowledge_gaps
            SET status='captured', note_path=?, resolved_at=?
            WHERE id=?
            """,
            (note_path, _utc_now_iso(), gap_id),
        )
        conn.commit()
    finally:
        conn.close()


def dismiss_gap(*, db_path: Path, gap_id: int) -> None:
    """Mark a pending gap as user-dismissed without creating a note."""
    init_knowledge_gaps(db_path)
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            UPDATE knowledge_gaps
            SET status='dismissed', resolved_at=?
            WHERE id=?
            """,
            (_utc_now_iso(), gap_id),
        )
        conn.commit()
    finally:
        conn.close()
