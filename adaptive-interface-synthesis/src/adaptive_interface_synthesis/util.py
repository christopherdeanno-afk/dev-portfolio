"""Small deterministic utilities shared by the pipeline."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json_bytes(value))


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def safe_slug(value: str, fallback: str = "program") -> str:
    result = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._").lower()
    return result or fallback


def chmod_read_only(path: Path) -> None:
    path.chmod(path.stat().st_mode & ~0o222)


def ensure_relative_to(path: Path, parent: Path) -> Path:
    resolved = path.resolve()
    root = parent.resolve()
    try:
        return resolved.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"{resolved} escapes {root}") from exc


def base_python_executable() -> str:
    """Return the base interpreter for dependency-free controlled probes when available.

    The PASS 05 supported target corpus is standard-library-only. Avoiding a heavyweight
    development virtual environment makes repeated evidence campaigns materially faster
    without changing the generated customer launch behavior.
    """
    candidate = Path(str(getattr(sys, "_base_executable", sys.executable)))
    return str(candidate if candidate.is_file() else Path(sys.executable))


def stable_environment(base: dict[str, str] | None = None) -> dict[str, str]:
    env = dict(base or os.environ)
    for key in list(env):
        if key.lower().endswith("_proxy") or key.lower() in {"http_proxy", "https_proxy", "all_proxy"}:
            env.pop(key, None)
    env.update({
        "PYTHONHASHSEED": "0",
        "PYTHONDONTWRITEBYTECODE": "1",
        "AIS_CONTROLLED_PROBE": "1",
        "NO_PROXY": "*",
        "no_proxy": "*",
    })
    return env
