from __future__ import annotations

from pathlib import Path

import pytest

from config.settings import ArchitectureConfig
from core.lifecycle_plan import INITIALIZATION_SEQUENCE, SHUTDOWN_SEQUENCE
from core.startup import ApplicationRuntime, LifecycleCleanupError
from debugger.events import clear_events, get_events


def _config() -> ArchitectureConfig:
    return ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )


def test_partial_startup_failure_rolls_back_completed_components_in_reverse(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import core.startup as startup

    calls: list[str] = []
    monkeypatch.setattr(startup, "initialize_debugger", lambda: calls.append("init_debugger"))
    monkeypatch.setattr(
        startup,
        "shutdown_debugger",
        lambda: calls.append("stop_debugger") or True,
    )
    monkeypatch.setattr(startup, "load_architecture_config", _config)
    monkeypatch.setattr(startup, "validate_config", lambda _config: True)
    monkeypatch.setattr(startup, "initialize_strainer", lambda _config: object())
    monkeypatch.setattr(startup, "run_startup_validation", lambda: True)
    monkeypatch.setattr(
        startup,
        "initialize_expansion",
        lambda _config: calls.append("init_expansion") or {},
    )
    monkeypatch.setattr(
        startup,
        "shutdown_expansion",
        lambda: calls.append("stop_expansion") or True,
    )
    monkeypatch.setattr(
        startup,
        "initialize_services",
        lambda _config: calls.append("init_services") or {},
    )
    monkeypatch.setattr(
        startup,
        "shutdown_services",
        lambda _state: calls.append("stop_services") or True,
    )

    def fail_gui(_config: ArchitectureConfig) -> object:
        calls.append("init_gui")
        raise RuntimeError("injected GUI initialization failure")

    monkeypatch.setattr(startup, "initialize_gui_router", fail_gui)

    with pytest.raises(RuntimeError, match="injected GUI initialization failure"):
        startup.initialize_application()

    assert calls[-3:] == ["stop_services", "stop_expansion", "stop_debugger"]


def test_observed_initialization_and_shutdown_match_declared_plan(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import core.startup as startup
    import expansion.bays.module_b as database

    monkeypatch.setattr(database, "PROJECT_ROOT", tmp_path)
    clear_events()
    runtime = startup.initialize_application()
    initialized = [
        str(event.details["component_id"])
        for event in get_events()
        if event.event_type == "startup.component_initialized"
    ]
    assert initialized == list(INITIALIZATION_SEQUENCE)

    clear_events()
    startup.shutdown_application(runtime)
    stopped = [
        str(event.details["component_id"])
        for event in get_events()
        if event.event_type == "startup.shutdown_component"
    ]
    assert stopped == list(SHUTDOWN_SEQUENCE)


def test_shutdown_attempts_every_component_after_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import core.startup as startup

    calls: list[str] = []
    runtime = ApplicationRuntime(_config(), object(), {}, {}, object())  # type: ignore[arg-type]

    def fail_gui(_state: object) -> bool:
        calls.append("gui_router")
        raise RuntimeError("GUI shutdown failed")

    monkeypatch.setattr(startup, "shutdown_gui", fail_gui)
    monkeypatch.setattr(
        startup,
        "shutdown_services",
        lambda _state: calls.append("service_manager") or True,
    )
    monkeypatch.setattr(startup, "shutdown_expansion", lambda: calls.append("expansion") or True)
    monkeypatch.setattr(startup, "shutdown_debugger", lambda: calls.append("debugger") or True)

    with pytest.raises(LifecycleCleanupError) as raised:
        startup.shutdown_application(runtime)

    assert calls == list(SHUTDOWN_SEQUENCE)
    assert raised.value.failures[0].component_id == "gui_router"
    assert "GUI shutdown failed" in raised.value.failures[0].traceback_text


def test_cleanup_false_result_is_recorded_as_failure() -> None:
    import core.startup as startup

    failures = startup._run_cleanups(
        (
            ("false_cleanup", lambda: False),
            ("successful_cleanup", lambda: True),
        ),
        "test.cleanup",
    )

    assert len(failures) == 1
    assert failures[0].component_id == "false_cleanup"
    assert "expected True" in failures[0].message
