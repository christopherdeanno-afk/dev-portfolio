from __future__ import annotations

from pathlib import Path

import pytest

from config.settings import ArchitectureConfig
from services import database_service
from services import service_manager


def test_service_manager_consumes_configured_database_provider(
    tmp_path: Path,
    monkeypatch,
) -> None:
    import expansion.bays.module_b as provider

    monkeypatch.setattr(provider, "PROJECT_ROOT", tmp_path)
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )

    state = service_manager.initialize(config)
    database_state = state["database_service"]
    try:
        assert database_state.provider_id == "expansion_b_database"
        assert database_service.execute(database_state, "nullable", None) is None
        assert database_service.execute(database_state, "nullable") is None
    finally:
        service_manager.shutdown(state)


def test_database_provider_false_validation_is_fatal(monkeypatch: pytest.MonkeyPatch) -> None:
    import expansion.bays.module_b as provider

    monkeypatch.setattr(provider, "validate", lambda: False)
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )

    with pytest.raises(RuntimeError, match="failed registered validation"):
        database_service.validate(config)


def test_application_owned_database_mode_skips_scaffold_provider() -> None:
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=(),
        active_database_provider=None,
    )

    state = service_manager.initialize(config)
    assert state["database_service"] is None
    with pytest.raises(RuntimeError, match="application-owned database mode"):
        database_service.execute(state["database_service"], "key")
    assert service_manager.shutdown(state) is True
