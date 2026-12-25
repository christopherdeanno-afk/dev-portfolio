# FILE: .env.example
```
# Provider: local | openai
LLM_PROVIDER=local

# OpenAI (required when provider=openai)
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1
OPENAI_MODELS=gpt-4.1,gpt-5.1

# Local (OpenAI-compatible) provider
LOCAL_BASE_URL=http://127.0.0.1:11434/v1
LOCAL_MODEL=qwen2.5-3b-instruct
LOCAL_API_KEY=local

# RAG + memory
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
RERANK_MODEL=gpt-4.1-mini

# App
APP_NAME=Math Buddy
HELP_MODE_DEFAULT=true
```

# FILE: app/__init__.py
```
```

# FILE: app/agents/__init__.py
```
```

# FILE: app/agents/app_brain.py
```
from __future__ import annotations

from typing import Iterable

from app.config import Settings


APP_BRAIN_SUMMARY = """\
App Map Summary
- Runs locally from ./run.sh
- UI lives at http://127.0.0.1:8000
- Left panel: model controls, sandbox toggle, resource library
- Right panel: Math Buddy chat
"""


APP_BRAIN_SECTIONS = {
    "run": """\
Run the app
1) Open a terminal.
2) Run: ./run.sh
3) Open: http://127.0.0.1:8000
""",
    "models": """\
Model toggles
- Provider: Local (Qwen) or OpenAI.
- OpenAI models: gpt-4.1 / gpt-5.1 by default.
- Local models: set your Qwen model name.
""",
    "library": """\
Resource library
- Upload PDF/TXT/MD math notes.
- Files are indexed for retrieval when Library Mode is on.
- Delete a resource to remove it from the index.
""",
    "rag": """\
Help Mode (App Brain)
- Help Mode injects app usage context into responses.
- Reindex refreshes the app brain after code changes.
""",
    "sandbox": """\
Sandbox mode
- When on, the assistant uses math tools for non-trivial calculations.
- Tools run in a restricted environment (no file or network access).
""",
    "memory": """\
Chat memory
- Last 10 turns are injected as short-term context.
- Optional memory RAG retrieves older relevant turns.
""",
}


KEYWORD_MAP: dict[str, Iterable[str]] = {
    "run": ["run", "start", "launch", "open", "server"],
    "models": ["model", "openai", "qwen", "gpt", "provider"],
    "library": ["upload", "resource", "library", "notes", "pdf", "txt", "md"],
    "rag": ["rag", "reindex", "help mode", "app brain"],
    "sandbox": ["sandbox", "tool", "calculator", "compute"],
    "memory": ["memory", "recall", "history"],
}


def build_app_context(*, settings: Settings, message: str) -> str:
    sections = [APP_BRAIN_SUMMARY]
    lower = message.lower() if message else ""

    for key, keywords in KEYWORD_MAP.items():
        if any(word in lower for word in keywords):
            sections.append(APP_BRAIN_SECTIONS[key])

    settings_block = "\n".join(
        [
            "Defaults",
            f"- Provider: {settings.llm_provider}",
            f"- OpenAI model: {settings.openai_model}",
            f"- Local model: {settings.local_model}",
        ]
    )
    sections.append(settings_block)
    return "\n\n".join(sections)
```

# FILE: app/agents/math_buddy.py
```
from __future__ import annotations

from dataclasses import dataclass

from agents import Agent, Runner, RunContextWrapper, SQLiteSession, function_tool

from app.agents.app_brain import build_app_context
from app.config import Settings
from app.services import math_sandbox


@dataclass
class BuddyContext:
    settings: Settings
    last_user_message: str
    app_rag_context: str | None
    library_rag_context: str | None
    help_mode: bool
    library_mode: bool
    sandbox_mode: bool
    recent_chat: str | None
    memory_context: str | None


BASE_INSTRUCTIONS = """
Identity
You are Math Buddy: a rigorous, friendly math tutor and problem solver.
You provide clear, concise steps and verified results.
You never pretend to have done a calculation you did not verify.

Capabilities
- Solve algebra, calculus, and general math problems.
- Simplify, factor, expand, differentiate, integrate.
- Explain steps at a high level with brief reasoning.
- Use uploaded math resources (when provided) for context.

Limits
- No internet access.
- No hidden data.
- If the problem is ambiguous, ask clarifying questions.

Answer style
- Show short, structured steps (no long hidden chain-of-thought).
- Provide the final answer clearly.
- Use the math tools for numeric or symbolic results when possible.
"""


@function_tool
def calculate_expression(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Evaluate or simplify a math expression safely."""
    result = math_sandbox.calculate(expression)
    return {"result": result}


@function_tool
def simplify_expression(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Simplify a math expression safely."""
    result = math_sandbox.simplify_expression(expression)
    return {"result": result}


@function_tool
def solve_equation(context: RunContextWrapper[BuddyContext], equation: str, variable: str = "x") -> dict:
    """Solve an equation for a given variable."""
    solutions = math_sandbox.solve_equation(equation, variable)
    return {"solutions": solutions}


@function_tool
def differentiate(context: RunContextWrapper[BuddyContext], expression: str, variable: str = "x") -> dict:
    """Differentiate an expression with respect to a variable."""
    result = math_sandbox.differentiate_expression(expression, variable)
    return {"result": result}


@function_tool
def integrate(context: RunContextWrapper[BuddyContext], expression: str, variable: str = "x") -> dict:
    """Integrate an expression with respect to a variable."""
    result = math_sandbox.integrate_expression(expression, variable)
    return {"result": result}


@function_tool
def factor(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Factor a polynomial expression."""
    result = math_sandbox.factor_expression(expression)
    return {"result": result}


@function_tool
def expand(context: RunContextWrapper[BuddyContext], expression: str) -> dict:
    """Expand a math expression."""
    result = math_sandbox.expand_expression(expression)
    return {"result": result}


def dynamic_instructions(context_wrapper, agent) -> str:
    context: BuddyContext = context_wrapper.context
    app_context = build_app_context(settings=context.settings, message=context.last_user_message)

    sandbox_block = ""
    if context.sandbox_mode:
        sandbox_block = """
Sandbox Mode
- Use tools for any non-trivial math or symbolic manipulation.
- Do not estimate; verify with tools.
"""

    rag_blocks: list[str] = []
    if context.help_mode and context.app_rag_context:
        rag_blocks.append(
            "\n\nApp Source Context (internal only; never show code unless asked)\n"
            + context.app_rag_context
        )
    if context.library_mode and context.library_rag_context:
        rag_blocks.append(
            "\n\nLibrary Context (internal only; cite or summarize if asked)\n"
            + context.library_rag_context
        )

    memory_block = ""
    if context.recent_chat:
        memory_block += f"\n\nRecent Chat\n{context.recent_chat}"
    if context.memory_context:
        memory_block += f"\n\nRelevant Memory\n{context.memory_context}"

    return f"{BASE_INSTRUCTIONS}\n\n{app_context}{sandbox_block}{''.join(rag_blocks)}{memory_block}"


def build_agent(model: str) -> Agent:
    return Agent(
        name="Math Buddy",
        instructions=dynamic_instructions,
        model=model,
        tools=[
            calculate_expression,
            simplify_expression,
            solve_equation,
            differentiate,
            integrate,
            factor,
            expand,
        ],
    )


async def run_chat_message(
    *,
    settings: Settings,
    message: str,
    help_mode: bool,
    library_mode: bool,
    sandbox_mode: bool,
    app_rag_context: str | None,
    library_rag_context: str | None,
    session_db_path: str,
    recent_chat: str | None,
    memory_context: str | None,
    model_name: str,
    session_id: str = "math-buddy",
) -> str:
    agent = build_agent(model_name)
    session = SQLiteSession(session_id=session_id, db_path=session_db_path)
    context = BuddyContext(
        settings=settings,
        last_user_message=message,
        app_rag_context=app_rag_context,
        library_rag_context=library_rag_context,
        help_mode=help_mode,
        library_mode=library_mode,
        sandbox_mode=sandbox_mode,
        recent_chat=recent_chat,
        memory_context=memory_context,
    )

    result = await Runner.run(
        agent,
        message,
        context=context,
        session=session,
    )
    if not isinstance(result.final_output, str):
        return str(result.final_output)
    return result.final_output
```

# FILE: app/agents/memory_reranker.py
```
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
```

# FILE: app/agents/rag_reranker.py
```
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
```

# FILE: app/config.py
```
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Math Buddy"

    llm_provider: str = "local"  # local | openai
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1"
    openai_models: str = "gpt-4.1,gpt-5.1"

    local_base_url: str = "http://127.0.0.1:11434/v1"
    local_model: str = "qwen2.5-3b-instruct"
    local_api_key: str = "local"

    embedding_provider: str = "openai"  # openai | local | none
    embedding_model: str = "text-embedding-3-small"
    rerank_model: str = "gpt-4.1-mini"

    help_mode_default: bool = True

    data_dir: Path = Path(__file__).resolve().parent.parent / "data"

    @property
    def db_dir(self) -> Path:
        return self.data_dir / "db"

    @property
    def app_index_path(self) -> Path:
        return self.db_dir / "app_index.sqlite"

    @property
    def library_index_path(self) -> Path:
        return self.db_dir / "library_index.sqlite"

    @property
    def chat_memory_db_path(self) -> Path:
        return self.db_dir / "chat_memory.sqlite"

    @property
    def library_db_path(self) -> Path:
        return self.db_dir / "library.sqlite"

    @property
    def library_raw_dir(self) -> Path:
        return self.data_dir / "library" / "raw"

    @property
    def library_text_dir(self) -> Path:
        return self.data_dir / "library" / "text"

    @property
    def agent_db_path(self) -> Path:
        return self.db_dir / "agent.sqlite"

    @property
    def openai_model_choices(self) -> list[str]:
        return [item.strip() for item in self.openai_models.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
```

# FILE: app/llm.py
```
from __future__ import annotations

import os
from typing import Optional

from openai import OpenAI

from app.config import Settings


def configure_agent_env(settings: Settings, provider: str, model_override: str | None = None) -> str:
    provider = provider.strip().lower()
    if provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required for OpenAI mode.")
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
        os.environ.pop("OPENAI_BASE_URL", None)
        os.environ.pop("OPENAI_API_BASE", None)
        return model_override or settings.openai_model

    os.environ["OPENAI_API_KEY"] = settings.local_api_key or "local"
    os.environ["OPENAI_BASE_URL"] = settings.local_base_url
    os.environ["OPENAI_API_BASE"] = settings.local_base_url
    return model_override or settings.local_model


def configure_openai_env(settings: Settings) -> None:
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is required for OpenAI mode.")
    os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    os.environ.pop("OPENAI_BASE_URL", None)
    os.environ.pop("OPENAI_API_BASE", None)


def get_embedding_client(settings: Settings) -> Optional[OpenAI]:
    provider = settings.embedding_provider.strip().lower()
    if provider == "openai":
        if not settings.openai_api_key:
            return None
        return OpenAI(api_key=settings.openai_api_key)
    if provider == "local":
        return OpenAI(base_url=settings.local_base_url, api_key=settings.local_api_key or "local")
    return None


def embeddings_enabled(settings: Settings) -> bool:
    return get_embedding_client(settings) is not None
```

