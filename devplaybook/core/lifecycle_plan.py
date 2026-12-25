"""Single source of truth for observable application lifecycle order."""

from __future__ import annotations


INITIALIZATION_SEQUENCE = (
    "debugger",
    "config",
    "config_validation",
    "strainer",
    "startup_validation",
    "expansion",
    "service_manager",
    "gui_router",
)

SHUTDOWN_SEQUENCE = (
    "gui_router",
    "service_manager",
    "expansion",
    "debugger",
)


def startup_sequence(active_gui: str) -> tuple[str, ...]:
    if not active_gui:
        raise ValueError("active_gui is required to build the startup sequence")
    return (
        "main",
        "logic_path",
        "startup",
        *INITIALIZATION_SEQUENCE,
        active_gui,
        "application",
    )


def validate() -> bool:
    if len(set(INITIALIZATION_SEQUENCE)) != len(INITIALIZATION_SEQUENCE):
        raise RuntimeError("initialization sequence contains duplicate component IDs")
    if len(set(SHUTDOWN_SEQUENCE)) != len(SHUTDOWN_SEQUENCE):
        raise RuntimeError("shutdown sequence contains duplicate component IDs")
    return True
