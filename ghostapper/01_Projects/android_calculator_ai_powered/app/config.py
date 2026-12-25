from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "AI Calculator"

    llm_provider: str = "openai"  # local | openai
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o"
    openai_models: str = "gpt-4o,gpt-4o-mini"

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
