"""Primary GUI route for the tiny test application."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any


ROUTE_READY = True


def validate() -> bool:
    return True


def initialize() -> dict[str, str]:
    return {"component": "gui_primary", "state": "initialized"}


def start(service_state: dict[str, Any]) -> str:
    _record_side_effect_if_requested("gui_primary.start")
    status = service_state["example_service"]
    if not isinstance(status, dict):
        raise RuntimeError("example_service state must be a dictionary")
    message = status.get("message")
    if not message:
        raise RuntimeError("example_service did not provide a message")
    return str(message)


def shutdown() -> bool:
    return True


def _record_side_effect_if_requested(event: str) -> None:
    sentinel = os.environ.get("DEVPLAYBOOK_SIDE_EFFECT_SENTINEL")
    if sentinel:
        Path(sentinel).write_text(event, encoding="utf-8")
