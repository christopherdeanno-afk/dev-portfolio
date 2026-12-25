"""Inspection-safe runtime context collection for fatal reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import os
import platform
import sys
from pathlib import Path
from typing import Any


SECRET_TOKENS = ("SECRET", "PASSWORD", "TOKEN", "KEY", "CREDENTIAL", "COOKIE")


@dataclass(frozen=True)
class RuntimeContext:
    component_id: str | None
    operation: str | None
    cwd: str
    argv: tuple[str, ...]
    python_executable: str
    python_version: str
    process_id: int
    platform: str
    environment: dict[str, str]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate() -> bool:
    collect_runtime_context(component_id="debugger_context", operation="validate")
    return True


def collect_runtime_context(
    *,
    component_id: str | None = None,
    operation: str | None = None,
    include_environment: bool = True,
) -> RuntimeContext:
    return RuntimeContext(
        component_id=component_id,
        operation=operation,
        cwd=str(Path.cwd()),
        argv=tuple(sys.argv),
        python_executable=sys.executable,
        python_version=sys.version.split()[0],
        process_id=os.getpid(),
        platform=platform.platform(),
        environment=redact_environment(os.environ) if include_environment else {},
    )


def redact_environment(environment: os._Environ[str]) -> dict[str, str]:
    safe: dict[str, str] = {}
    for key, value in sorted(environment.items()):
        if not key.startswith("DEVPLAYBOOK_"):
            continue
        safe[key] = "REDACTED" if _is_secret_name(key) else value
    return safe


def _is_secret_name(name: str) -> bool:
    normalized = name.upper()
    return any(token in normalized for token in SECRET_TOKENS)

