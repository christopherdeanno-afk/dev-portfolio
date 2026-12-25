from __future__ import annotations
import re
from typing import Iterable

MAX_CONTEXT_MESSAGES = 24
MAX_CONTEXT_CHARS_PER_MESSAGE = 4000

def sanitize_context(recent_context: Iterable[dict[str, str]]) -> list[dict[str, str]]:
    safe: list[dict[str, str]] = []
    for item in list(recent_context)[-MAX_CONTEXT_MESSAGES:]:
        role = item.get("role", "user")
        content = item.get("content", "")
        if role not in ("user", "assistant"):
            continue
        if not isinstance(content, str) or not content.strip():
            continue
        safe.append({"role": role, "content": content[:MAX_CONTEXT_CHARS_PER_MESSAGE]})
    return safe

def redact_text(value: str) -> str:
    value = re.sub(r"Bearer\s+[A-Za-z0-9._\-]+", "Bearer [REDACTED]", value)
    value = re.sub(r"sk-[A-Za-z0-9_\-]+", "sk-[REDACTED]", value)
    value = re.sub(r"(?i)(password|purchase_token|authorization|cookie)=([^\s&]+)", r"\1=[REDACTED]", value)
    return value
