"""Hybrid RAG retriever: embeddings + BM25 + cross-rerank + prompt packing."""

from __future__ import annotations

import json
import math
import os
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.agents.rag_reranker import rerank_chunks
from app.rag.prompt_packer import format_packed_chunks, pack_retrieved_chunks


@dataclass
class RetrievedChunk:
    path: str
    start_line: int
    end_line: int
    content: str
    score: float
    semantic_score: float = 0.0
    lexical_score: float = 0.0


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity in [-1, 1]."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def _build_fts_query(query: str) -> str:
    """Build a safe FTS5 query from user text."""
    tokens = re.findall(r"[a-zA-Z0-9_]{2,}", query.lower())
    if not tokens:
        return ""
    # Keep ordering and remove duplicates.
    seen: set[str] = set()
    unique: list[str] = []
    for token in tokens:
        if token in seen:
            continue
        seen.add(token)
        unique.append(token)
        if len(unique) >= 16:
            break
    return " OR ".join(unique)


def _safe_bm25_to_score(raw_bm25: float) -> float:
    """Convert BM25 (lower is better) into a bounded [0,1] score."""
    clamped = max(0.0, float(raw_bm25))
    return 1.0 / (1.0 + clamped)


def _create_client(api_key: str):
    try:
        from openai import OpenAI
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("The `openai` package is required for retrieval.") from exc
    return OpenAI(api_key=api_key)


class RagRetriever:
    """Retriever that merges semantic and lexical search before reranking."""

    def __init__(
        self,
        *,
        db_path: Path,
        embedding_model: str,
        rerank_model: str,
        api_key: str | None = None,
    ) -> None:
        self.db_path = Path(db_path)
        self.embedding_model = embedding_model
        self.rerank_model = rerank_model
        self.api_key = (api_key or os.getenv("OPENAI_API_KEY", "")).strip()
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required for query embeddings.")
        if not self.db_path.exists():
            raise RuntimeError(f"RAG index not found at {self.db_path}. Run indexing first.")
        self.client = _create_client(self.api_key)

    def _embed_query(self, query: str) -> list[float]:
        response = self.client.embeddings.create(model=self.embedding_model, input=[query])
        return response.data[0].embedding

    def _load_semantic_rows(self) -> list[dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        try:
            rows = conn.execute(
                "SELECT id, path, start_line, end_line, content, embedding FROM chunks"
            ).fetchall()
        finally:
            conn.close()

        loaded: list[dict[str, Any]] = []
        for row in rows:
            try:
                embedding = json.loads(row[5])
            except json.JSONDecodeError:
                continue
            loaded.append(
                {
                    "id": int(row[0]),
                    "path": str(row[1]),
                    "start_line": int(row[2]),
                    "end_line": int(row[3]),
                    "content": str(row[4]),
                    "embedding": embedding,
                }
            )
        return loaded

    def _search_lexical(self, query: str, limit: int) -> list[dict[str, Any]]:
        fts_query = _build_fts_query(query)
        if not fts_query:
            return []

        conn = sqlite3.connect(self.db_path)
        try:
            try:
                rows = conn.execute(
                    """
                    SELECT
                        c.id,
                        c.path,
                        c.start_line,
                        c.end_line,
                        c.content,
                        bm25(chunks_fts) AS bm25_score
                    FROM chunks_fts
                    JOIN chunks c ON c.id = chunks_fts.rowid
                    WHERE chunks_fts MATCH ?
                    ORDER BY bm25(chunks_fts)
                    LIMIT ?
                    """,
                    (fts_query, limit),
                ).fetchall()
            except sqlite3.OperationalError:
                # FTS table may be missing on older indexes; semantic still works.
                return []
        finally:
            conn.close()

        return [
            {
                "id": int(row[0]),
                "path": str(row[1]),
                "start_line": int(row[2]),
                "end_line": int(row[3]),
                "content": str(row[4]),
                "bm25_score": float(row[5]),
            }
            for row in rows
        ]

    def retrieve(
        self,
        *,
        query: str,
        top_k: int = 8,
        semantic_prefilter_k: int = 24,
        lexical_prefilter_k: int = 24,
        rerank_prefilter_k: int = 30,
    ) -> list[RetrievedChunk]:
        query = query.strip()
        if not query:
            return []

        query_embedding = self._embed_query(query)
        semantic_rows = self._load_semantic_rows()
        lexical_rows = self._search_lexical(query, lexical_prefilter_k)

        semantic_scored: list[dict[str, Any]] = []
        for row in semantic_rows:
            score = _cosine_similarity(query_embedding, row["embedding"])
            row_copy = dict(row)
            row_copy["semantic_score"] = score
            semantic_scored.append(row_copy)
        semantic_scored.sort(key=lambda item: item["semantic_score"], reverse=True)
        semantic_candidates = semantic_scored[:semantic_prefilter_k]

        # Merge semantic and lexical candidates by chunk id.
        merged: dict[int, dict[str, Any]] = {}
        for row in semantic_candidates:
            merged[row["id"]] = {
                "id": row["id"],
                "path": row["path"],
                "start_line": row["start_line"],
                "end_line": row["end_line"],
                "content": row["content"],
                "semantic_score": float(row["semantic_score"]),
                "lexical_score": 0.0,
            }

        for row in lexical_rows:
            lexical_score = _safe_bm25_to_score(row["bm25_score"])
            existing = merged.get(row["id"])
            if existing is None:
                merged[row["id"]] = {
                    "id": row["id"],
                    "path": row["path"],
                    "start_line": row["start_line"],
                    "end_line": row["end_line"],
                    "content": row["content"],
                    "semantic_score": 0.0,
                    "lexical_score": lexical_score,
                }
            else:
                existing["lexical_score"] = max(existing["lexical_score"], lexical_score)

        if not merged:
            return []

        # Hybrid pre-rank before expensive cross-rerank.
        merged_list = list(merged.values())
        for item in merged_list:
            item["hybrid_score"] = (item["semantic_score"] * 0.7) + (item["lexical_score"] * 0.3)
        merged_list.sort(key=lambda item: item["hybrid_score"], reverse=True)
        candidates = merged_list[: max(top_k, rerank_prefilter_k)]

        rerank_payload = [
            {
                "path": item["path"],
                "start_line": item["start_line"],
                "end_line": item["end_line"],
                "content": item["content"],
                "score": item["hybrid_score"],
            }
            for item in candidates
        ]
        order = rerank_chunks(
            query=query,
            chunks=rerank_payload,
            model=self.rerank_model,
            api_key=self.api_key,
            max_return=top_k,
        )
        if not order:
            order = list(range(min(top_k, len(candidates))))

        selected: list[RetrievedChunk] = []
        for rank, idx in enumerate(order):
            if idx < 0 or idx >= len(candidates):
                continue
            item = candidates[idx]
            # Assign a monotonic score preserving rerank order while exposing
            # underlying hybrid signal for debugging.
            rerank_score = float(top_k - rank) + float(item["hybrid_score"])
            selected.append(
                RetrievedChunk(
                    path=item["path"],
                    start_line=int(item["start_line"]),
                    end_line=int(item["end_line"]),
                    content=item["content"],
                    score=rerank_score,
                    semantic_score=float(item["semantic_score"]),
                    lexical_score=float(item["lexical_score"]),
                )
            )
            if len(selected) >= top_k:
                break

        return selected


def retrieve_app_context(
    *,
    query: str,
    db_path: Path,
    embed_model: str,
    rerank_model: str,
    api_key: str | None = None,
    top_k: int = 8,
    semantic_prefilter_k: int = 24,
    lexical_prefilter_k: int = 24,
    rerank_prefilter_k: int = 30,
) -> list[RetrievedChunk]:
    retriever = RagRetriever(
        db_path=db_path,
        embedding_model=embed_model,
        rerank_model=rerank_model,
        api_key=api_key,
    )
    return retriever.retrieve(
        query=query,
        top_k=top_k,
        semantic_prefilter_k=semantic_prefilter_k,
        lexical_prefilter_k=lexical_prefilter_k,
        rerank_prefilter_k=rerank_prefilter_k,
    )


def format_retrieved_chunks(
    chunks: list[RetrievedChunk],
    max_chars: int = 9000,
    max_chunk_chars: int = 1400,
) -> str:
    packed = pack_retrieved_chunks(
        chunks=chunks,
        max_total_chars=max_chars,
        max_chunk_chars=max_chunk_chars,
    )
    return format_packed_chunks(packed)
