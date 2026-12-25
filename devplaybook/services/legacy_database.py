"""Explicitly strained legacy database adapter."""

from strainer import require_not_strained

COMPONENT_ID = "legacy_database"


def validate() -> bool:
    return True


def connect() -> None:
    require_not_strained(COMPONENT_ID)


def execute(_connection: object, _key: str, _value: object | None = None) -> None:
    require_not_strained(COMPONENT_ID)


def disconnect(_connection: object) -> None:
    require_not_strained(COMPONENT_ID)
