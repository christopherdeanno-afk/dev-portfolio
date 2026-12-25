"""Fail-fast business-ID resolution for assigned expansion components."""

from __future__ import annotations

from importlib import import_module
from types import ModuleType
from typing import Any, Callable

from config.settings import ArchitectureConfig, load_architecture_config
from core.validation import require_true_result
from expansion.registry import (
    BayDefinition,
    ExpansionRegistryError,
    audit_bays,
    get_bay_by_component_id,
)
from strainer import StrainerState, require_not_strained


NON_EXECUTABLE_STATUSES = frozenset(
    {
        "UNASSIGNED",
        "DISABLED",
        "STRAINED",
        "REPLACED",
        "FAILED_VALIDATION",
        "MISSING",
        "UNKNOWN",
    }
)


class ComponentResolutionError(RuntimeError):
    """Base error for business-ID component resolution failures."""


class ComponentNotRegisteredError(ComponentResolutionError):
    """Raised when no assigned bay owns a requested component ID."""


class ComponentUnavailableError(ComponentResolutionError):
    """Raised when a registered component cannot execute in its declared state."""


class ComponentInactiveError(ComponentResolutionError):
    """Raised when active runtime resolution targets an inactive component."""


class ComponentImportError(ComponentResolutionError):
    """Raised when an assigned component module cannot be imported."""


class ComponentValidationError(ComponentResolutionError):
    """Raised when an assigned component does not validate literally True."""


class ComponentEntryPointError(ComponentResolutionError):
    """Raised when a requested public entry point is absent or not callable."""


def validate() -> bool:
    return audit_bays()


def load_registered_component(
    component_id: str,
    config: ArchitectureConfig | None = None,
) -> ModuleType:
    """Load and validate an assigned component without granting active status."""
    current = config or load_architecture_config()
    bay = _registered_bay(component_id)
    if bay.status in NON_EXECUTABLE_STATUSES:
        raise ComponentUnavailableError(
            f'component "{component_id}" has non-executable declared status '
            f'"{bay.status}"'
        )
    require_not_strained(
        component_id,
        StrainerState(frozenset(current.strained_modules)),
    )
    try:
        module = import_module(bay.module_import)
    except Exception as exc:
        raise ComponentImportError(
            f'component "{component_id}" cannot import assigned module '
            f'"{bay.module_import}"'
        ) from exc
    validator = getattr(module, "validate", None)
    if not callable(validator):
        raise ComponentValidationError(
            f'component "{component_id}" does not expose callable validate()'
        )
    try:
        require_true_result(
            validator(),
            component_id=component_id,
            operation="validate()",
        )
    except Exception as exc:
        raise ComponentValidationError(
            f'component "{component_id}" failed registered validation'
        ) from exc
    return module


def load_active_component(
    component_id: str,
    config: ArchitectureConfig | None = None,
) -> ModuleType:
    """Load a component only when the current application profile activates it."""
    current = config or load_architecture_config()
    if component_id not in current.active_expansions:
        raise ComponentInactiveError(f'component "{component_id}" is not active')
    return load_registered_component(component_id, current)


def resolve_registered_entry_point(
    component_id: str,
    entry_point: str,
    config: ArchitectureConfig | None = None,
) -> Callable[..., Any]:
    bay = _registered_bay(component_id)
    module = load_registered_component(component_id, config)
    return _entry_point(bay, module, entry_point)


def resolve_active_entry_point(
    component_id: str,
    entry_point: str,
    config: ArchitectureConfig | None = None,
) -> Callable[..., Any]:
    bay = _registered_bay(component_id)
    module = load_active_component(component_id, config)
    return _entry_point(bay, module, entry_point)


def _registered_bay(component_id: str) -> BayDefinition:
    if not isinstance(component_id, str) or not component_id:
        raise ComponentNotRegisteredError("component_id must be a non-empty string")
    try:
        bay = get_bay_by_component_id(component_id)
    except ExpansionRegistryError as exc:
        raise ComponentNotRegisteredError(
            f'component "{component_id}" is not assigned to an expansion bay'
        ) from exc
    if not bay.assigned:
        raise ComponentNotRegisteredError(
            f'component "{component_id}" refers to unassigned bay "{bay.slot_id}"'
        )
    return bay


def _entry_point(
    bay: BayDefinition,
    module: ModuleType,
    entry_point: str,
) -> Callable[..., Any]:
    if not isinstance(entry_point, str) or not entry_point:
        raise ComponentEntryPointError("entry_point must be a non-empty string")
    if entry_point not in bay.entry_points:
        raise ComponentEntryPointError(
            f'component "{bay.component_id}" does not declare entry point '
            f'"{entry_point}"'
        )
    candidate = getattr(module, entry_point, None)
    if not callable(candidate):
        raise ComponentEntryPointError(
            f'component "{bay.component_id}" entry point "{entry_point}" '
            "is not callable"
        )
    return candidate
