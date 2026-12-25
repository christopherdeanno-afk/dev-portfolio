"""Pre-wired A-ZZ expansion subsystem."""

from __future__ import annotations

from importlib import import_module

from config.settings import ArchitectureConfig, load_architecture_config
from core.validation import require_true_result
from expansion.registry import audit_bays, get_bays
from expansion.runtime import (
    load_active_component,
    load_registered_component,
    resolve_active_entry_point,
    resolve_registered_entry_point,
)


__all__ = [
    "initialize",
    "load_active_component",
    "load_registered_component",
    "resolve_active_entry_point",
    "resolve_registered_entry_point",
    "shutdown",
    "validate",
]


def validate(config: ArchitectureConfig | None = None) -> bool:
    current = config or load_architecture_config()
    audit_bays()
    for bay in get_bays():
        if bay.assigned:
            if bay.component_id in current.strained_modules:
                continue
            load_registered_component(bay.component_id, current)
            continue
        module = import_module(bay.module_import)
        validator = getattr(module, "validate", None)
        if not callable(validator):
            raise RuntimeError(
                f'expansion bay "{bay.slot_id}" component "{bay.component_id}" '
                "does not expose validate()"
            )
        require_true_result(
            validator(),
            component_id=bay.component_id,
            operation="validate()",
        )
    return True


def initialize(config: ArchitectureConfig | None = None) -> dict[str, str]:
    current = config or load_architecture_config()
    validate(current)
    bays = get_bays()
    known = {bay.component_id for bay in bays}
    unknown = set(current.active_expansions).difference(known)
    if unknown:
        raise RuntimeError(f"unknown active expansion(s): {sorted(unknown)}")
    return {
        bay.component_id: (
            "ACTIVE" if bay.component_id in current.active_expansions else bay.status
        )
        for bay in bays
    }


def shutdown() -> bool:
    return True
