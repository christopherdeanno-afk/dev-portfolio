"""Explicit module quarantine logic."""

from __future__ import annotations

from dataclasses import dataclass

from config.settings import ArchitectureConfig, load_architecture_config
from strainer.validation import validate_strainer_config


@dataclass(frozen=True)
class StrainerState:
    strained_modules: frozenset[str]


class StrainedExecutionBlocked(RuntimeError):
    """Raised when execution tries to enter a strained component."""


def validate() -> bool:
    validate_strainer_config(load_architecture_config())
    return True


def initialize(config: ArchitectureConfig | None = None) -> StrainerState:
    current = config or load_architecture_config()
    validate_strainer_config(current)
    return StrainerState(frozenset(current.strained_modules))


def is_strained(component_id: str, state: StrainerState | None = None) -> bool:
    current = state or initialize()
    return component_id in current.strained_modules


def require_not_strained(component_id: str, state: StrainerState | None = None) -> bool:
    if is_strained(component_id, state):
        raise StrainedExecutionBlocked(
            f'component "{component_id}" is strained; execution is blocked'
        )
    return True
