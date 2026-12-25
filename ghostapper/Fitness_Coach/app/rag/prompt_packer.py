"""Utilities for packing retrieval context into a bounded prompt budget."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.rag.retriever import RetrievedChunk


@dataclass
class PackedChunk:
    """Chunk plus the final packed excerpt selected for prompt injection."""

    header: str
    excerpt: str
    source_id: str
    score: float


def pack_retrieved_chunks(
    *,
    chunks: list["RetrievedChunk"],
    max_total_chars: int,
    max_chunk_chars: int = 1400,
) -> list[PackedChunk]:
    """Pack chunks into a fixed budget while preserving source diversity.

    Strategy:
    - Keep retrieval rank order.
    - Deduplicate exact source ranges.
    - Truncate each chunk to a per-chunk budget.
    - Stop when total budget is consumed.
    """
    if not chunks or max_total_chars <= 0:
        return []

    packed: list[PackedChunk] = []
    seen_sources: set[str] = set()
    remaining = max_total_chars

    for idx, chunk in enumerate(chunks, start=1):
        source_id = f"{chunk.path}:{chunk.start_line}-{chunk.end_line}"
        if source_id in seen_sources:
            continue
        seen_sources.add(source_id)

        header = f"[{idx}] {source_id} (score={chunk.score:.4f})"
        # Reserve room for header + spacing so we do not overrun budget.
        header_cost = len(header) + 2
        if header_cost >= remaining:
            break

        excerpt_budget = min(max_chunk_chars, max(0, remaining - header_cost))
        text = chunk.content.strip()
        if len(text) > excerpt_budget:
            text = text[:excerpt_budget].rstrip() + "..."

        if not text:
            continue

        packed_item = PackedChunk(
            header=header,
            excerpt=text,
            source_id=source_id,
            score=chunk.score,
        )
        packed.append(packed_item)

        remaining -= header_cost + len(text) + 1
        if remaining <= 0:
            break

    return packed


def format_packed_chunks(chunks: list[PackedChunk]) -> str:
    """Render packed chunks in the citation-friendly format used by the agent."""
    if not chunks:
        return ""
    parts: list[str] = []
    for chunk in chunks:
        parts.append(f"{chunk.header}\n{chunk.excerpt}")
    return "\n\n".join(parts).strip()
