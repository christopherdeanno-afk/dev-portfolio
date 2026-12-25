"""Local GGUF model runtime via llama.cpp OpenAI-compatible server."""

from __future__ import annotations

import os
import subprocess
import threading
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from openai import OpenAI

from app.config import Settings

_SERVER_LOCK = threading.Lock()
_SERVER_PROCESS: subprocess.Popen | None = None


def _base_url(settings: Settings) -> str:
    return f"http://{settings.local_llama_host}:{settings.local_llama_port}"


def _is_server_ready(base_url: str) -> bool:
    for endpoint in ("/health", "/v1/models"):
        try:
            with urlopen(f"{base_url}{endpoint}", timeout=1.5) as response:  # noqa: S310
                if 200 <= response.status < 500:
                    return True
        except URLError:
            continue
        except Exception:
            continue
    return False


def _start_server(settings: Settings) -> None:
    global _SERVER_PROCESS

    model_path = Path(settings.local_model_path)
    if not model_path.exists():
        raise RuntimeError(
            f"Local model not found at {model_path}. "
            "Copy a GGUF model there or set LOCAL_MODEL_PATH."
        )

    llama_bin = Path(settings.local_llama_server_bin)
    if not llama_bin.exists():
        raise RuntimeError(
            f"llama-server binary not found at {llama_bin}. "
            "Set LOCAL_LLAMA_SERVER_BIN to a valid llama.cpp server binary."
        )

    logs_dir = Path(settings.logs_dir)
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / "local_llama_server.log"
    log_handle = open(log_path, "a", encoding="utf-8")

    env = os.environ.copy()
    existing_ld = env.get("LD_LIBRARY_PATH", "")
    env["LD_LIBRARY_PATH"] = f"{llama_bin.parent}:{existing_ld}" if existing_ld else str(llama_bin.parent)

    cmd = [
        str(llama_bin),
        "--model",
        str(model_path),
        "--host",
        settings.local_llama_host,
        "--port",
        str(settings.local_llama_port),
        "--ctx-size",
        str(settings.local_llama_ctx),
        "--n-gpu-layers",
        "0",
        "--threads",
        str(settings.local_llama_threads),
        "--parallel",
        "1",
    ]

    _SERVER_PROCESS = subprocess.Popen(  # noqa: S603
        cmd,
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        env=env,
        start_new_session=True,
    )


def ensure_local_server(settings: Settings) -> str:
    """
    Ensure local llama.cpp server is running and reachable.

    Returns the base URL when ready.
    """
    base_url = _base_url(settings)
    if _is_server_ready(base_url):
        return base_url

    with _SERVER_LOCK:
        # Double-check inside lock for concurrent callers.
        if _is_server_ready(base_url):
            return base_url

        _start_server(settings)

    deadline = time.time() + settings.local_llama_start_timeout_sec
    while time.time() < deadline:
        if _is_server_ready(base_url):
            return base_url
        time.sleep(0.5)

    raise RuntimeError(
        f"Timed out waiting for local llama server at {base_url}. "
        f"Check logs in {Path(settings.logs_dir) / 'local_llama_server.log'}."
    )


def _resolve_server_model_id(client: OpenAI, fallback: str) -> str:
    """Pick model id exposed by local server; fallback to configured name."""
    try:
        model_list = client.models.list()
        models = list(model_list.data or [])
    except Exception:
        return fallback
    if not models:
        return fallback
    ids = [m.id for m in models if getattr(m, "id", None)]
    if fallback in ids:
        return fallback
    return ids[0]


def chat_with_local_model(
    *,
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    max_completion_tokens: int = 1200,
    temperature: float = 0.2,
) -> str:
    """Run one local model chat completion through llama.cpp server."""
    base_url = ensure_local_server(settings)
    client = OpenAI(base_url=f"{base_url}/v1", api_key="local-key")
    model_id = _resolve_server_model_id(client, settings.local_model_name)

    response = client.chat.completions.create(
        model=model_id,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_completion_tokens=max_completion_tokens,
    )
    return (response.choices[0].message.content or "").strip()
