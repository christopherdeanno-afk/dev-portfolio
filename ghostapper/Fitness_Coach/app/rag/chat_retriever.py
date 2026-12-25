"""Chat memory retriever with semantic prefilter and cross-reranking."""

from __future__ import annotations

import json
import math
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from openai import OpenAI

from app.agents.memory_reranker import rerank_memory


@dataclass
class RetrievedMemory:
    role: str
    content: str
    created_at: str
    score: float


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _embed_query(client: OpenAI, model: str, query: str) -> list[float]:
    response = client.embeddings.create(model=model, input=[query])
    return response.data[0].embedding


def _since_iso(days: int) -> str:
    since = datetime.utcnow() - timedelta(days=days)
    return since.isoformat()


def retrieve_recent_chat(
    *,
    db_path: str | Path,
    limit: int = 10,
) -> list[dict]:
    """Retrieve latest chat records in chronological order."""
    db_path = Path(db_path)
    if not db_path.exists():
        return []

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT role, content, created_at
            FROM chat_memory
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        )
        rows = cursor.fetchall()
        return [dict(row) for row in reversed(rows)]
    except sqlite3.OperationalError:
        # Backward compatibility if table has not been migrated yet.
        return []
    finally:
        conn.close()


async def retrieve_relevant_memory(
    *,
    query: str,
    db_path: str | Path,
    embed_model: str,
    rerank_model: str,
    api_key: str,
    top_k: int = 5,
    prefilter_k: int = 15,
    history_days: int = 365,
) -> list[RetrievedMemory]:
    """Retrieve semantically relevant memory snippets for the current message."""
    db_path = Path(db_path)
    if not db_path.exists():
        return []

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    since = _since_iso(history_days)
    try:
        cursor.execute(
            """
            SELECT role, content, created_at, embedding
            FROM chat_memory
            WHERE created_at >= ?
            AND embedding IS NOT NULL
            ORDER BY created_at DESC
            """,
            (since,),
        )
        records = [dict(row) for row in cursor.fetchall()]
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()

    if not records:
        return []

    client = OpenAI(api_key=api_key)
    query_emb = _embed_query(client, embed_model, query)

    scored: list[tuple[float, dict]] = []
    for record in records:
        try:
            emb = json.loads(record["embedding"])
        except (TypeError, json.JSONDecodeError):
            continue
        score = _cosine_similarity(query_emb, emb)
        scored.append((score, record))

    scored.sort(key=lambda item: item[0], reverse=True)
    candidates = [record for _, record in scored[:prefilter_k]]
    if not candidates:
        return []

    # Cross-rerank candidates for higher conversational relevance.
    reranked = rerank_memory(
        query=query,
        snippets=candidates,
        model=rerank_model,
        api_key=api_key,
        max_return=top_k,
    )

    selected: list[RetrievedMemory] = []
    for rank, idx in enumerate(reranked):
        if idx < 0 or idx >= len(candidates):
            continue
        record = candidates[idx]
        selected.append(
            RetrievedMemory(
                role=str(record.get("role", "")),
                content=str(record.get("content", "")),
                created_at=str(record.get("created_at", "")),
                score=float(top_k - rank),
            )
        )
    return selected[:top_k]


def format_recent_chat(messages: list[dict], max_chars: int = 3500) -> str:
    if not messages:
        return ""

    lines: list[str] = []
    remaining = max_chars
    for msg in messages:
        role = msg.get("role", "unknown")
        content = str(msg.get("content", "")).strip()
        created_at = msg.get("created_at", "")
        if len(content) > 220:
            content = content[:220] + "..."
        line = f"[{role}] {created_at}: {content}"
        if len(line) + 1 > remaining:
            break
        lines.append(line)
        remaining -= len(line) + 1
    return "\n".join(lines)


def format_relevant_memory(memories: list[RetrievedMemory], max_chars: int = 3500) -> str:
    if not memories:
        return ""

    lines: list[str] = []
    remaining = max_chars
    for mem in memories:
        content = mem.content.strip()
        if len(content) > 220:
            content = content[:220] + "..."
        line = f"[{mem.role}] {mem.created_at} (rank_score: {mem.score:.2f}): {content}"
        if len(line) + 1 > remaining:
            break
        lines.append(line)
        remaining -= len(line) + 1
    return "\n".join(lines)

