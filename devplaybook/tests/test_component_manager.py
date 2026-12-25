from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

from developer_tools.component_manager import ComponentManager
from developer_tools.create_project import create_project


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _run_manager(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, "developer_tools/component_manager.py", *args],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env=environment,
    )


def test_component_manager_exposes_available_bays_and_inert_intake() -> None:
    manager = ComponentManager()
    bays = manager.available_bays()

    assert bays
    assert all(not bay.assigned for bay in bays)
    assert all(path.parent.name == "intake" for path in manager.intake_sources())


def test_component_manager_integrates_real_source_transactionally(tmp_path: Path) -> None:
    slot_id = ComponentManager().available_bays()[0].slot_id
    target_slot_id = ComponentManager().available_bays()[1].slot_id
    project = create_project(
        tmp_path / "IntegratedApp",
        project_name="Integrated App",
        validate_clone=False,
    )
    source = project / "intake" / "invoice_service.py"
    source.write_text(
        "def validate() -> bool:\n"
        "    return True\n\n"
        "def create_invoice() -> dict[str, str]:\n"
        "    from services.example_service import get_status\n"
        "    return get_status()\n",
        encoding="utf-8",
    )

    result = _run_manager(
        project,
        "integrate",
        slot_id,
        str(source),
        "--id",
        "invoice_service",
        "--display-name",
        "Invoice Service",
        "--role",
        "service",
        "--contract",
        "service",
        "--entry-points",
        "validate,create_invoice",
        "--no-tests",
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assignments = json.loads(
        (project / "expansion" / "assignments.json").read_text(encoding="utf-8")
    )["assignments"]
    assert assignments[slot_id]["component_id"] == "invoice_service"
    assert "create_invoice" in (
        project / "expansion" / "bays" / f"{slot_id}.py"
    ).read_text(encoding="utf-8")

    old_source = project / "intake" / "old_service.py"
    old_source.write_text(
        "def validate() -> bool:\n    return True\n",
        encoding="utf-8",
    )
    old_integration = _run_manager(
        project,
        "integrate",
        target_slot_id,
        str(old_source),
        "--id",
        "old_service",
        "--role",
        "service",
        "--contract",
        "service",
        "--entry-points",
        "validate",
        "--no-tests",
    )
    assert old_integration.returncode == 0, old_integration.stdout + old_integration.stderr

    update = _run_manager(
        project,
        "update",
        "invoice_service",
        "--depends-on",
        "example_service",
        "--calls",
        "example_service",
        "--notes",
        "Wired to the example service.",
        "--replaces",
        "old_service",
        "--no-tests",
    )
    assert update.returncode == 0, update.stdout + update.stderr
    updated_assignments = json.loads(
        (project / "expansion" / "assignments.json").read_text(encoding="utf-8")
    )["assignments"]
    assert updated_assignments[slot_id]["calls"] == ["example_service"]
    assert updated_assignments[slot_id]["replaces"] == "old_service"
    assert updated_assignments[target_slot_id]["replaced_by"] == "invoice_service"
    assert updated_assignments[target_slot_id]["status"] == "REPLACED"

    before_failed_update = (project / "expansion" / "assignments.json").read_bytes()
    failed_update = _run_manager(
        project,
        "update",
        "invoice_service",
        "--calls",
        "component_that_does_not_exist",
        "--no-tests",
    )
    assert failed_update.returncode == 1
    assert "metadata was restored" in failed_update.stderr
    assert (project / "expansion" / "assignments.json").read_bytes() == before_failed_update

    validation = subprocess.run(
        [sys.executable, "logic_path.py", "--validate"],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
    )
    assert validation.returncode == 0, validation.stdout + validation.stderr


def test_failed_integration_restores_bay_and_assignment(tmp_path: Path) -> None:
    slot_id = ComponentManager().available_bays()[0].slot_id
    project = create_project(
        tmp_path / "RollbackApp",
        project_name="Rollback App",
        validate_clone=False,
    )
    source = project / "intake" / "broken_registration.py"
    source.write_text("def validate() -> bool:\n    return True\n", encoding="utf-8")
    bay_path = project / "expansion" / "bays" / f"{slot_id}.py"
    original_bay = bay_path.read_bytes()
    original_assignments = (project / "expansion" / "assignments.json").read_bytes()

    result = _run_manager(
        project,
        "integrate",
        slot_id,
        str(source),
        "--id",
        "broken_registration",
        "--role",
        "service",
        "--contract",
        "service",
        "--entry-points",
        "validate",
        "--depends-on",
        "component_that_does_not_exist",
        "--no-tests",
    )

    assert result.returncode == 1
    assert "was restored to UNASSIGNED" in result.stderr
    assert bay_path.read_bytes() == original_bay
    assert (project / "expansion" / "assignments.json").read_bytes() == original_assignments


def test_inspection_unsafe_source_is_rejected_before_bay_changes(tmp_path: Path) -> None:
    slot_id = ComponentManager().available_bays()[0].slot_id
    project = create_project(
        tmp_path / "UnsafeApp",
        project_name="Unsafe App",
        validate_clone=False,
    )
    source = project / "intake" / "unsafe_module.py"
    side_effect = tmp_path / "should-not-exist"
    source.write_text(
        "from pathlib import Path\n"
        f"Path({str(side_effect)!r}).write_text('side effect')\n\n"
        "def validate() -> bool:\n"
        "    return True\n",
        encoding="utf-8",
    )
    bay_path = project / "expansion" / "bays" / f"{slot_id}.py"
    original_bay = bay_path.read_bytes()

    result = _run_manager(
        project,
        "integrate",
        slot_id,
        str(source),
        "--id",
        "unsafe_module",
        "--role",
        "service",
        "--contract",
        "service",
        "--entry-points",
        "validate",
        "--no-tests",
    )

    assert result.returncode == 1
    assert "inspection-unsafe top-level statement" in result.stderr
    assert bay_path.read_bytes() == original_bay
    assert not side_effect.exists()


def test_application_profile_configuration_is_transactional_and_runnable(
    tmp_path: Path,
) -> None:
    slot_id = ComponentManager().available_bays()[0].slot_id
    project = create_project(
        tmp_path / "ProfileApp",
        project_name="Profile App",
        validate_clone=False,
    )
    source = project / "intake" / "profile_application.py"
    source.write_text(
        "def validate() -> bool:\n"
        "    return True\n\n"
        "def smoke_test() -> bool:\n"
        "    return True\n\n"
        "def main(argv=None) -> int:\n"
        "    print('PROFILE APPLICATION RAN', list(argv or ()))\n"
        "    return 0\n",
        encoding="utf-8",
    )
    integration = _run_manager(
        project,
        "integrate",
        slot_id,
        str(source),
        "--id",
        "profile_application",
        "--display-name",
        "Profile Application",
        "--role",
        "application",
        "--contract",
        "developer_tool",
        "--entry-points",
        "validate,smoke_test,main",
        "--no-tests",
    )
    assert integration.returncode == 0, integration.stdout + integration.stderr

    configure = _run_manager(
        project,
        "profile",
        "configure",
        "--profile-id",
        "profile-app",
        "--application-name",
        "Profile App",
        "--entry-component",
        "profile_application",
        "--entry-point",
        "main",
        "--argument-mode",
        "argv",
        "--smoke-test-entry-point",
        "smoke_test",
        "--active-gui",
        "gui_primary",
        "--strained-modules",
        "legacy_database",
        "--active-expansions",
        "expansion_b_database,profile_application",
        "--database-provider",
        "none",
        "--no-tests",
    )
    assert configure.returncode == 0, configure.stdout + configure.stderr

    profile_path = project / "config" / "application_profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    assert profile["configured"] is True
    assert profile["entry_component"] == "profile_application"
    assert profile["active_expansions"] == [
        "expansion_b_database",
        "profile_application",
    ]
    assert profile["active_database_provider"] is None

    smoke = subprocess.run(
        [sys.executable, "application_launcher.py", "--smoke-test"],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert smoke.returncode == 0, smoke.stdout + smoke.stderr
    assert "APPLICATION SMOKE TEST: PASS" in smoke.stdout

    launch = subprocess.run(
        [sys.executable, "application_launcher.py", "one", "two"],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert launch.returncode == 0, launch.stdout + launch.stderr
    assert "PROFILE APPLICATION RAN ['one', 'two']" in launch.stdout

    before_invalid_update = profile_path.read_bytes()
    invalid = _run_manager(
        project,
        "profile",
        "configure",
        "--profile-id",
        "profile-app",
        "--application-name",
        "Profile App",
        "--entry-component",
        "profile_application",
        "--entry-point",
        "main",
        "--argument-mode",
        "argv",
        "--smoke-test-entry-point",
        "smoke_test",
        "--active-gui",
        "gui_that_does_not_exist",
        "--strained-modules",
        "legacy_database",
        "--active-expansions",
        "expansion_b_database,profile_application",
        "--database-provider",
        "expansion_b_database",
        "--no-tests",
    )
    assert invalid.returncode == 1
    assert "assigned active GUI" in invalid.stderr
    assert profile_path.read_bytes() == before_invalid_update

    application_path = project / "expansion" / "bays" / f"{slot_id}.py"
    application_source = application_path.read_text(encoding="utf-8")
    application_path.write_text(
        application_source.replace(
            "def smoke_test() -> bool:\n    return True",
            "def smoke_test() -> bool:\n    return False",
            1,
        ),
        encoding="utf-8",
    )
    smoke_rejected = _run_manager(
        project,
        "profile",
        "configure",
        "--profile-id",
        "profile-app",
        "--application-name",
        "Profile App",
        "--entry-component",
        "profile_application",
        "--entry-point",
        "main",
        "--argument-mode",
        "argv",
        "--smoke-test-entry-point",
        "smoke_test",
        "--active-gui",
        "gui_primary",
        "--strained-modules",
        "legacy_database",
        "--active-expansions",
        "expansion_b_database,profile_application",
        "--database-provider",
        "expansion_b_database",
        "--no-tests",
    )
    assert smoke_rejected.returncode == 1
    assert "application_launcher.py --smoke-test" in smoke_rejected.stderr
    assert "previous profile was restored" in smoke_rejected.stderr
    assert profile_path.read_bytes() == before_invalid_update
