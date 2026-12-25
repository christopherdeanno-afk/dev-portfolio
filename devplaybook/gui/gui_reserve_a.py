"""Runnable alternate GUI route kept ready for configuration switching."""

from __future__ import annotations

from typing import Any

ROUTE_READY = True


def validate() -> bool:
    return True


def initialize() -> dict[str, str]:
    return {"component": "gui_reserve_a", "state": "initialized"}


def start(service_state: dict[str, Any]) -> str:
    status = service_state["example_service"]
    if not isinstance(status, dict):
        raise RuntimeError("example_service state must be a dictionary")
    message = status.get("message")
    if not message:
        raise RuntimeError("example_service did not provide a message")
    return f"{message} [gui_reserve_a]"


def shutdown() -> bool:
    return True
