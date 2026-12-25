from __future__ import annotations

import json
import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from openai import OpenAI

from app.agents.memory_reranker import rerank_memory
from app.rag.chat_index import ChatMemoryIndex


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


async def retrieve_chat_memory(
    *,
    query: str,
    db_path: str | Path,
    embed_model: str,
    rerank_model: str | None,
    client: OpenAI | None,
    top_k: int = 8,
    prefilter_k: int = 20,
    history_days: int = 365,
    enable_rerank: bool = True,
) -> list[RetrievedMemory]:
    if client is None:
        return []

    chat_index = ChatMemoryIndex(Path(db_path))
    rows = chat_index.list_records_since(_since_iso(history_days))
    if not rows:
        return []

    query_embedding = _embed_query(client, embed_model, query)

    scored: list[RetrievedMemory] = []
    for row in rows:
        embedding = json.loads(row["embedding"])
        if not embedding:
            continue
        score = _cosine_similarity(query_embedding, embedding)
        scored.append(
            RetrievedMemory(
                role=row["role"],
                content=row["content"],
                created_at=row["created_at"],
                score=score,
            )
        )

    scored.sort(key=lambda item: item.score, reverse=True)
    prefiltered = scored[:prefilter_k]

    if enable_rerank and rerank_model and prefiltered:
        indices = await rerank_memory(query, [item.__dict__ for item in prefiltered], rerank_model)
        if indices:
            reranked = [prefiltered[i] for i in indices if i < len(prefiltered)]
            return reranked[:top_k]

    return prefiltered[:top_k]


def format_chat_memory(chunks: list[RetrievedMemory]) -> str:
    if not chunks:
        return ""
    lines = []
    for chunk in chunks:
        lines.append(f"{chunk.role} ({chunk.created_at}): {chunk.content}")
    return "\n".join(lines)
