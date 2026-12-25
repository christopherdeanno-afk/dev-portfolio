from __future__ import annotations

from typing import List

from agents import Agent, Runner
from pydantic import BaseModel, Field


class RerankResult(BaseModel):
    indices: List[int] = Field(..., description="List of indices in descending relevance")


RERANK_INSTRUCTIONS = """
You are a reranker. Given a query and numbered snippets, select the most relevant snippet indices.
Return only JSON matching the schema. Prefer explanations and user-facing guidance over raw code.
"""


async def rerank_chunks(query: str, chunks: list[dict], model: str) -> list[int]:
    if not chunks:
        return []

    numbered = []
    for i, chunk in enumerate(chunks):
        numbered.append(
            "\n".join(
                [
                    f"[{i}] {chunk['path']}:{chunk['start_line']}-{chunk['end_line']}",
                    chunk["content"],
                ]
            )
        )

    prompt = "\n\n".join([f"Query: {query}", "Snippets:", "\n\n".join(numbered)])

    agent = Agent(
        name="RAG Reranker",
        instructions=RERANK_INSTRUCTIONS,
        output_type=RerankResult,
        model=model,
    )
    result = await Runner.run(agent, prompt)
    output = result.final_output
    if isinstance(output, RerankResult):
        return output.indices
    return []
