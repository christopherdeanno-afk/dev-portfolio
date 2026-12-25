from __future__ import annotations

from types import SimpleNamespace

import pytest

from config.settings import ArchitectureConfig
from gui.router import initialize as initialize_gui_router
from gui.router import shutdown as shutdown_gui
from gui.router import start_active_gui
from services import legacy_database
from strainer import StrainedExecutionBlocked, require_not_strained


def test_strainer_guard_blocks_strained_legacy_database() -> None:
    with pytest.raises(StrainedExecutionBlocked):
        legacy_database.connect()


def test_strainer_guard_allows_unstrained_component() -> None:
    assert require_not_strained("example_service") is True


def test_gui_router_rejects_unassigned_reserve_route_at_initialization() -> None:
    config = ArchitectureConfig(
        active_gui="gui_reserve_b",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )

    with pytest.raises(RuntimeError, match="structurally valid but not assigned"):
        initialize_gui_router(config)


def test_gui_router_can_switch_to_runnable_alternate() -> None:
    config = ArchitectureConfig(
        active_gui="gui_reserve_a",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )
    state = initialize_gui_router(config)
    try:
        result = start_active_gui(
            state,
            {"example_service": {"message": "alternate route works"}},
        )
    finally:
        shutdown_gui(state)

    assert result == "alternate route works [gui_reserve_a]"


def test_gui_router_rejects_false_validation(monkeypatch: pytest.MonkeyPatch) -> None:
    import gui.router as router

    module = SimpleNamespace(
        validate=lambda: False,
        initialize=lambda: {},
        start=lambda _state: "unused",
        shutdown=lambda: True,
    )
    monkeypatch.setattr(router, "GUI_ROUTES", ("false_gui",))
    monkeypatch.setattr(router, "import_module", lambda _module_name: module)

    with pytest.raises(RuntimeError, match="false_gui.*expected True"):
        router.validate()
