from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-5.5")
    manager_model: str = Field(default="o3")
    embedding_model: str = Field(default="text-embedding-3-small")
    # Cross-rerank model. User requested gpt-4.1 for ranking behavior.
    rerank_model: str = Field(default="gpt-4.1")

    top_k: int = Field(default=8, ge=1, le=20)
    semantic_prefilter_k: int = Field(default=24, ge=4, le=100)
    lexical_prefilter_k: int = Field(default=24, ge=4, le=100)
    rerank_prefilter_k: int = Field(default=30, ge=4, le=120)
    rag_context_max_chars: int = Field(default=9000, ge=1000, le=30000)
    rag_chunk_max_chars: int = Field(default=1400, ge=400, le=6000)
    memory_prefilter_k: int = Field(default=20, ge=4, le=100)
    memory_top_k: int = Field(default=5, ge=1, le=30)

    # When true, if citation validation fails we return a clearly labeled
    # unverified answer rather than a hard refusal.
    allow_unverified_fallback: bool = Field(default=True)
    enable_o3_parallel_manager: bool = Field(default=True)
    manager_timeout_sec: int = Field(default=30, ge=5, le=120)

    # Chat runtime provider control.
    # openai = existing tool-enabled path; local = local GGUF model path.
    default_chat_mode: str = Field(default="openai")

    data_dir: Path = Field(default=Path("data"))
    db_dir: Path = Field(default=Path("data/db"))
    rag_db_path: Path = Field(default=Path("data/db/rag_index.sqlite"))
    chat_memory_db_path: Path = Field(default=Path("data/db/chat_memory.sqlite"))
    knowledge_gaps_db_path: Path = Field(default=Path("data/db/knowledge_gaps.sqlite"))
    knowledge_notes_dir: Path = Field(default=Path("research/user_knowledge_notes"))
    logs_dir: Path = Field(default=Path("data/logs"))
    models_dir: Path = Field(default=Path("models/llm"))

    # Local model runtime (llama.cpp server compatible endpoint).
    local_model_path: Path = Field(default=Path("models/llm/SmolLM2-360M-Instruct-Q4_K_M.gguf"))
    local_model_name: str = Field(default="smollm2-360m-instruct-q4")
    local_llama_server_bin: Path = Field(default=Path("runtime/llama_cpp/bin/llama-server"))
    local_llama_host: str = Field(default="127.0.0.1")
    local_llama_port: int = Field(default=8091, ge=1025, le=65535)
    local_llama_ctx: int = Field(default=8192, ge=1024, le=131072)
    local_llama_threads: int = Field(default=8, ge=1, le=64)
    local_llama_start_timeout_sec: int = Field(default=30, ge=5, le=180)

    # Enables the "teach me this" recovery lane for citation-gate misses.
    enable_knowledge_capture: bool = Field(default=True)


def ensure_runtime_dirs(settings: Settings) -> None:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.db_dir.mkdir(parents=True, exist_ok=True)
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    settings.knowledge_notes_dir.mkdir(parents=True, exist_ok=True)
    settings.models_dir.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    ensure_runtime_dirs(settings)
    return settings
