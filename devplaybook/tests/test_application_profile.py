from __future__ import annotations

import json
from pathlib import Path

import pytest

import application_launcher
from config.application_profile import (
    ApplicationProfile,
    ApplicationProfileError,
    load_application_profile,
)
from config.settings import ArchitectureConfig, load_architecture_config
from config.validation import validate as validate_config
import logic_path


def _profile(**changes: object) -> ApplicationProfile:
    values: dict[str, object] = {
        "profile_id": "test-profile",
        "application_name": "Test Application",
        "configured": True,
        "entry_component": "expansion_b_database",
        "entry_point": "validate",
        "argument_mode": "none",
        "smoke_test_entry_point": "validate",
        "active_gui": "gui_primary",
        "disabled_guis": (),
        "strained_modules": ("legacy_database",),
        "active_expansions": ("expansion_b_database",),
        "active_database_provider": "expansion_b_database",
    }
    values.update(changes)
    return ApplicationProfile(**values)  # type: ignore[arg-type]


def test_current_profile_is_complete_and_internally_consistent() -> None:
    profile = load_application_profile()

    assert profile.profile_id
    assert profile.application_name
    if profile.configured:
        assert profile.entry_component is not None
        assert profile.entry_point is not None
        assert profile.smoke_test_entry_point is not None
    else:
        assert profile.entry_component is None
        assert profile.entry_point is None
        assert profile.smoke_test_entry_point is None


def test_profile_loader_rejects_unknown_fields_and_partial_configuration(
    tmp_path: Path,
) -> None:
    document = _profile().as_document()
    document["unexpected"] = True
    path = tmp_path / "profile.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(ApplicationProfileError, match="unknown field"):
        load_application_profile(path)

    partial = _profile(configured=False, entry_point=None).as_document()
    path.write_text(json.dumps(partial), encoding="utf-8")
    with pytest.raises(ApplicationProfileError, match="must not declare"):
        load_application_profile(path)


def test_profile_supplies_architecture_defaults_and_environment_overrides(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    profile = _profile()
    monkeypatch.setenv("DEVPLAYBOOK_ACTIVE_GUI", "gui_reserve_a")
    monkeypatch.setenv("DEVPLAYBOOK_APPLICATION_ARGUMENT_MODE", "argv")

    config = load_architecture_config(profile)

    assert config.active_gui == "gui_reserve_a"
    assert config.active_expansions == ("expansion_b_database",)
    assert config.application_configured is True
    assert config.application_entry_component == "expansion_b_database"
    assert config.application_entry_point == "validate"
    assert config.application_argument_mode == "argv"


def test_profile_supports_explicit_application_owned_database_mode() -> None:
    profile = _profile(active_database_provider=None)

    assert profile.as_document()["active_database_provider"] is None
    config = load_architecture_config(profile)
    assert config.active_database_provider is None
    assert validate_config(config) is True


def test_configured_profile_is_validated_against_real_assignment() -> None:
    profile = _profile()
    config = load_architecture_config(profile)
    registry = logic_path.build_registry(config=config)

    assert logic_path.LogicPathValidator(registry).validate() is True
    launcher = registry.get("application_launcher")
    assert launcher.process_root is True
    assert launcher.resolves == ("expansion_b_database",)


def test_profile_entry_points_must_be_declared_by_assigned_component() -> None:
    profile = _profile(entry_point="missing_entry")
    config = load_architecture_config(profile)
    registry = logic_path.build_registry(config=config)

    with pytest.raises(logic_path.ContractViolationError, match="missing_entry"):
        logic_path.LogicPathValidator(registry).validate()


def test_standard_launcher_runs_real_profile_smoke_test(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
        application_configured=True,
        application_entry_component="expansion_b_database",
        application_entry_point="validate",
        application_smoke_test_entry_point="validate",
    )
    monkeypatch.setattr(logic_path, "bootstrap", lambda: None)
    monkeypatch.setattr(application_launcher, "load_architecture_config", lambda: config)

    assert application_launcher.smoke_test() is True
    assert application_launcher.main(["--smoke-test"]) == 0
    assert "APPLICATION SMOKE TEST: PASS" in capsys.readouterr().out


def test_launcher_refuses_unconfigured_profile(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
    )
    monkeypatch.setattr(logic_path, "bootstrap", lambda: None)
    monkeypatch.setattr(application_launcher, "load_architecture_config", lambda: config)
    with pytest.raises(
        application_launcher.ApplicationNotConfiguredError,
        match="not configured",
    ):
        application_launcher.run()


def test_launcher_uses_declared_argument_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = ArchitectureConfig(
        active_gui="gui_primary",
        disabled_guis=(),
        strained_modules=("legacy_database",),
        active_expansions=("expansion_b_database",),
        active_database_provider="expansion_b_database",
        application_configured=True,
        application_entry_component="expansion_b_database",
        application_entry_point="run_test",
        application_argument_mode="argv",
        application_smoke_test_entry_point="validate",
    )
    observed: list[object] = []
    monkeypatch.setattr(logic_path, "bootstrap", lambda: None)
    monkeypatch.setattr(application_launcher, "load_architecture_config", lambda: config)
    monkeypatch.setattr(
        application_launcher,
        "resolve_active_entry_point",
        lambda _component_id, _entry_point, _config: (
            lambda argv: observed.append(argv) or 7
        ),
    )

    assert application_launcher.run(["one", "two"]) == 7
    assert observed == [["one", "two"]]
