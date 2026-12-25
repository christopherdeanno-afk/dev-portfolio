"""Reranking helper specialized for chat-memory snippets."""

from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI


RERANK_MEMORY_PROMPT = """
You rerank past chat snippets for conversational relevance.
Return JSON only:
{"indices":[...]}

Rules:
- Prioritize snippets that preserve user preferences, constraints, and goals.
- Prefer newer snippets when relevance is tied.
- Only include valid indices in descending relevance order.
""".strip()


def _extract_indices(raw: str, limit: int) -> list[int]:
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

    out: list[int] = []
    for item in raw_indices:
        if isinstance(item, int) and 0 <= item < limit and item not in out:
            out.append(item)
    return out


def rerank_memory(
    *,
    query: str,
    snippets: list[dict[str, Any]],
    model: str,
    api_key: str | None = None,
    max_return: int | None = None,
) -> list[int]:
    if not snippets:
        return []

    client = OpenAI(api_key=(api_key or os.getenv("OPENAI_API_KEY", "")).strip() or None)

    blocks: list[str] = []
    for idx, snippet in enumerate(snippets):
        content = str(snippet.get("content", "")).strip()
        if len(content) > 1000:
            content = content[:1000] + "..."
        blocks.append(
            "\n".join(
                [
                    f"[{idx}] ({snippet.get('role', '')}) {snippet.get('created_at', '')}",
                    content,
                ]
            )
        )

    prompt = "\n\n".join(
        [
            f"Query: {query}",
            "Snippets:",
            "\n\n".join(blocks),
        ]
    )

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": RERANK_MEMORY_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
            max_completion_tokens=300,
        )
        content = response.choices[0].message.content or ""
        ranked = _extract_indices(content, len(snippets))
    except Exception:
        ranked = []

    if not ranked:
        ranked = list(range(len(snippets)))

    if max_return is not None:
        return ranked[:max_return]
    return ranked

