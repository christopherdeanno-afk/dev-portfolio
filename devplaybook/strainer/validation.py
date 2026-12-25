"""Validation for the strainer configuration."""

from __future__ import annotations

from config.settings import ArchitectureConfig


class StrainerValidationError(RuntimeError):
    """Raised when strainer configuration is invalid."""


def validate() -> bool:
    return True


def validate_strainer_config(config: ArchitectureConfig) -> bool:
    seen: set[str] = set()
    for component_id in config.strained_modules:
        if not component_id:
            raise StrainerValidationError("strained component IDs must not be empty")
        if component_id in seen:
            raise StrainerValidationError(f'duplicate strained component "{component_id}"')
        seen.add(component_id)
    return True

