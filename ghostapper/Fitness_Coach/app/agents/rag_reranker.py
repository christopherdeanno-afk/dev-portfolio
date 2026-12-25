"""Cross-encoder-style reranking for RAG candidates.

This module keeps reranking isolated so retrieval can evolve without touching
agent logic. The model receives a short list of candidate snippets and returns
an ordered list of indices from most to least relevant.
"""

from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI


RERANK_SYSTEM_PROMPT = """
You are a retrieval reranker.
Given a user query and numbered snippets, return JSON:
{"indices":[...]}

Rules:
- Only include valid snippet indices.
- Sort indices by descending relevance.
- Prefer snippets that directly answer the query over tangential mentions.
- Prefer concrete implementation and evidence details when available.
- For app-behavior questions, strongly prefer current runtime code/docs:
  app/, research/, scientific_papers/txt/, README.md, USER_MANUAL.md,
  LAYMAN_GUIDE.md, TECHNICAL_README.md.
- De-prioritize historical build logs/plans/status snapshots unless the query
  explicitly asks for project history.
- Return JSON only, with no prose.
""".strip()


def _extract_indices(raw: str, limit: int) -> list[int]:
    """Parse model output safely and normalize to a bounded index list."""
    text = raw.strip()
    if "{" in text and "}" in text:
        text = text[text.find("{") : text.rfind("}") + 1]
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return []

    raw_indices = payload.get("indices")
    if not isinstance(raw_indices, list):
        return []

    clean: list[int] = []
    for item in raw_indices:
        if not isinstance(item, int):
            continue
        if 0 <= item < limit and item not in clean:
            clean.append(item)
    return clean


def rerank_chunks(
    *,
    query: str,
    chunks: list[dict[str, Any]],
    model: str,
    api_key: str | None = None,
    max_return: int | None = None,
) -> list[int]:
    """Return candidate indices in descending relevance.

    Falls back to the input order if the reranker call or JSON parsing fails.
    """
    if not chunks:
        return []

    client = OpenAI(api_key=(api_key or os.getenv("OPENAI_API_KEY", "")).strip() or None)

    numbered_blocks: list[str] = []
    for idx, chunk in enumerate(chunks):
        snippet = str(chunk.get("content", "")).strip()
        if len(snippet) > 1200:
            snippet = snippet[:1200] + "..."
        numbered_blocks.append(
            "\n".join(
                [
                    f"[{idx}] {chunk.get('path', '')}:{chunk.get('start_line', '')}-{chunk.get('end_line', '')}",
                    snippet,
                ]
            )
        )

    user_prompt = "\n\n".join(
        [
            f"Query: {query}",
            "Snippets:",
            "\n\n".join(numbered_blocks),
        ]
    )

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": RERANK_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0,
            max_completion_tokens=400,
        )
        content = response.choices[0].message.content or ""
        ranked = _extract_indices(content, len(chunks))
    except Exception:
        ranked = []

    if not ranked:
        ranked = list(range(len(chunks)))

    if max_return is not None:
        return ranked[:max_return]
    return ranked
