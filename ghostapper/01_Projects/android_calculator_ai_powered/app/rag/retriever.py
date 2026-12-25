from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import List

from openai import OpenAI

from app.agents.rag_reranker import rerank_chunks
from app.rag.indexer import RagIndex


@dataclass
class RetrievedChunk:
    path: str
    start_line: int
    end_line: int
    content: str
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


async def retrieve_context(
    *,
    query: str,
    db_path: str | Path,
    embed_model: str,
    rerank_model: str | None,
    client: OpenAI | None,
    top_k: int = 5,
    prefilter_k: int = 12,
    enable_rerank: bool = True,
) -> list[RetrievedChunk]:
    if client is None:
        return []
    rag_index = RagIndex(Path(db_path))
    chunks = rag_index.list_chunks()
    if not chunks:
        return []

    query_embedding = _embed_query(client, embed_model, query)

    scored: List[RetrievedChunk] = []
    for chunk in chunks:
        embedding = json.loads(chunk["embedding"])
        score = _cosine_similarity(query_embedding, embedding)
        scored.append(
            RetrievedChunk(
                path=chunk["path"],
                start_line=chunk["start_line"],
                end_line=chunk["end_line"],
                content=chunk["content"],
                score=score,
            )
        )

    scored.sort(key=lambda item: item.score, reverse=True)
    prefiltered = scored[:prefilter_k]

    if enable_rerank and rerank_model and prefiltered:
        indices = await rerank_chunks(query, [chunk.__dict__ for chunk in prefiltered], rerank_model)
        if indices:
            reranked = [prefiltered[i] for i in indices if i < len(prefiltered)]
            return reranked[:top_k]

    return prefiltered[:top_k]


def format_retrieved_chunks(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return ""
    blocks = []
    for chunk in chunks:
        snippet = chunk.content.strip()
        if len(snippet) > 1200:
            snippet = snippet[:1200] + "..."
        blocks.append(
            "\n".join(
                [
                    f"File: {chunk.path}",
                    f"Lines: {chunk.start_line}-{chunk.end_line}",
                    "Content:",
                    snippet,
                ]
            )
        )
    return "\n\n---\n\n".join(blocks)
