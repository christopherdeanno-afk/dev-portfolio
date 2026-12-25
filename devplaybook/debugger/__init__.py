"""Debugging subsystem."""

from importlib import import_module
from typing import Any

__all__ = [
    "enter_manual_debugger",
    "initialize",
    "inspect_runtime",
    "record_event",
    "run_with_traceback",
    "shutdown",
    "validate",
]


def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(f"module 'debugger' has no attribute {name!r}")
    runtime = import_module("debugger.debugger")
    return getattr(runtime, name)
