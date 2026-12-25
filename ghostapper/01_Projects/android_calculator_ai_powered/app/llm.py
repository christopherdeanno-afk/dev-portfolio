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
