from __future__ import annotations

from types import SimpleNamespace

import pytest

from config.settings import ArchitectureConfig
from expansion.runtime import (
    ComponentEntryPointError,
    ComponentInactiveError,
    ComponentNotRegisteredError,
    ComponentUnavailableError,
    ComponentValidationError,
    load_active_component,
    load_registered_component,
    resolve_active_entry_point,
)
from expansion.registry import available_bays
from strainer import StrainedExecutionBlocked


def _config(
    *,
    active_expansions: tuple[str, ...] = (),
    strained_modules: tuple[str, ...] = ("legacy_database",),
) -> ArchitectureConfig:
    return ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=strained_modules,
        active_expansions=active_expansions,
        active_database_provider="expansion_b_database",
    )


def test_registered_resolution_validates_without_requiring_activation() -> None:
    module = load_registered_component("expansion_b_database", _config())

    assert module.__name__ == "expansion.bays.module_b"


def test_active_resolution_requires_explicit_activation() -> None:
    with pytest.raises(ComponentInactiveError, match="expansion_b_database.*not active"):
        load_active_component("expansion_b_database", _config())

    module = load_active_component(
        "expansion_b_database",
        _config(active_expansions=("expansion_b_database",)),
    )
    assert module.__name__ == "expansion.bays.module_b"


def test_runtime_resolution_rejects_unknown_unassigned_and_strained_components() -> None:
    with pytest.raises(ComponentNotRegisteredError, match="not assigned"):
        load_registered_component("not_registered", _config())
    unassigned_component_id = available_bays()[0].component_id
    with pytest.raises(ComponentNotRegisteredError, match="unassigned bay"):
        load_registered_component(unassigned_component_id, _config())
    with pytest.raises(StrainedExecutionBlocked, match="execution is blocked"):
        load_registered_component(
            "expansion_b_database",
            _config(strained_modules=("expansion_b_database",)),
        )


def test_runtime_resolution_rejects_replaced_component(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import expansion.runtime as runtime

    bay = SimpleNamespace(
        assigned=True,
        component_id="replaced_component",
        entry_points=("validate",),
        module_import="expansion.bays.module_a",
        slot_id="module_a",
        status="REPLACED",
    )
    monkeypatch.setattr(runtime, "get_bay_by_component_id", lambda _component_id: bay)

    with pytest.raises(ComponentUnavailableError, match="REPLACED"):
        runtime.load_registered_component("replaced_component", _config())


def test_runtime_resolution_rejects_false_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import expansion.runtime as runtime

    bay = SimpleNamespace(
        assigned=True,
        component_id="false_component",
        entry_points=("validate",),
        module_import="expansion.bays.module_a",
        slot_id="module_a",
        status="AVAILABLE",
    )
    monkeypatch.setattr(runtime, "get_bay_by_component_id", lambda _component_id: bay)
    monkeypatch.setattr(
        runtime,
        "import_module",
        lambda _module_import: SimpleNamespace(validate=lambda: False),
    )

    with pytest.raises(ComponentValidationError, match="failed registered validation"):
        runtime.load_registered_component("false_component", _config())


def test_entry_point_resolution_requires_declared_callable() -> None:
    config = _config(active_expansions=("expansion_b_database",))
    connect = resolve_active_entry_point("expansion_b_database", "connect", config)
    assert callable(connect)

    with pytest.raises(ComponentEntryPointError, match="does not declare"):
        resolve_active_entry_point("expansion_b_database", "missing", config)
