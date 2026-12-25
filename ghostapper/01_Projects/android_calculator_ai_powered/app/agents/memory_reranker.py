from __future__ import annotations

from typing import List

from agents import Agent, Runner
from pydantic import BaseModel, Field


class MemoryRerankResult(BaseModel):
    indices: List[int] = Field(..., description="List of indices in descending relevance")


RERANK_INSTRUCTIONS = """
You are a reranker for chat memory. Given a user query and numbered past chat snippets,
return the most relevant snippet indices in descending order.
Return only JSON matching the schema.
"""


async def rerank_memory(query: str, snippets: list[dict], model: str) -> list[int]:
    if not snippets:
        return []

    numbered = []
    for i, snippet in enumerate(snippets):
        role = snippet.get("role", "unknown")
        created_at = snippet.get("created_at", "")
        content = snippet.get("content", "")
        numbered.append(
            "\n".join(
                [
                    f"[{i}] {role} @ {created_at}",
                    content,
                ]
            )
        )

    prompt = "\n\n".join([f"Query: {query}", "Snippets:", "\n\n".join(numbered)])

    agent = Agent(
        name="Memory Reranker",
        instructions=RERANK_INSTRUCTIONS,
        output_type=MemoryRerankResult,
        model=model,
    )
    result = await Runner.run(agent, prompt)
    output = result.final_output
    if isinstance(output, MemoryRerankResult):
        return output.indices
    return []
