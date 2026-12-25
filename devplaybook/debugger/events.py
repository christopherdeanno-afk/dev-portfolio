"""In-memory debugger event stream for runtime observation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from threading import Lock
from typing import Any


@dataclass(frozen=True)
class DebugEvent:
    sequence: int
    timestamp_utc: str
    event_type: str
    details: dict[str, object]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


_EVENT_LOCK = Lock()
_EVENTS: list[DebugEvent] = []
_NEXT_SEQUENCE = 1


def validate() -> bool:
    record_event("debugger.events.validate", {"component_id": "debugger_events"})
    clear_events()
    return True


def record_event(event_type: str, details: dict[str, object] | None = None) -> DebugEvent:
    if not event_type:
        raise RuntimeError("debug event_type is required")
    global _NEXT_SEQUENCE
    with _EVENT_LOCK:
        event = DebugEvent(
            sequence=_NEXT_SEQUENCE,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            event_type=event_type,
            details=dict(details or {}),
        )
        _NEXT_SEQUENCE += 1
        _EVENTS.append(event)
        return event


def get_events() -> tuple[DebugEvent, ...]:
    with _EVENT_LOCK:
        return tuple(_EVENTS)


def clear_events() -> None:
    global _NEXT_SEQUENCE
    with _EVENT_LOCK:
        _EVENTS.clear()
        _NEXT_SEQUENCE = 1
