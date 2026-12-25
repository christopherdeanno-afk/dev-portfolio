from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from string import ascii_lowercase

from developer_tools.create_project import create_project


def _available_slots(project: Path, count: int) -> tuple[str, ...]:
    assignments = json.loads(
        (project / "expansion" / "assignments.json").read_text(encoding="utf-8")
    )["assignments"]
    labels = [*ascii_lowercase]
    labels.extend(f"{first}{second}" for first in ascii_lowercase for second in ascii_lowercase)
    available = tuple(
        f"module_{label}"
        for label in labels
        if f"module_{label}" not in assignments
    )
    assert len(available) >= count
    return available[:count]


def _run_manager(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "developer_tools/component_manager.py", *args],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )


def _write_sources(project: Path, prefix: str) -> tuple[Path, Path]:
    leaf = project / "intake" / f"{prefix}_leaf.py"
    leaf.write_text(
        "def validate() -> bool:\n"
        "    return True\n\n"
        "def value() -> int:\n"
        "    return 42\n",
        encoding="utf-8",
    )
    application = project / "intake" / f"{prefix}_application.py"
    application.write_text(
        "def validate() -> bool:\n"
        "    return True\n\n"
        "def smoke_test() -> bool:\n"
        "    from expansion.runtime import resolve_registered_entry_point\n"
        f"    value = resolve_registered_entry_point('{prefix}_leaf', 'value')\n"
        "    return value() == 42\n\n"
        "def main(argv=None) -> int:\n"
        "    from expansion.runtime import resolve_active_entry_point\n"
        f"    value = resolve_active_entry_point('{prefix}_leaf', 'value')\n"
        f"    print('{prefix.upper()} APPLICATION', value(), list(argv or ()))\n"
        "    return 0\n",
        encoding="utf-8",
    )
    return leaf, application


def _plan(
    *,
    prefix: str,
    leaf_slot: str,
    application_slot: str,
    leaf_source: Path,
    application_source: Path,
    active_gui: str = "gui_primary",
) -> dict[str, object]:
    return {
        "schema_version": 1,
        "components": [
            {
                "slot_id": leaf_slot,
                "source": leaf_source.name,
                "component_id": f"{prefix}_leaf",
                "display_name": f"{prefix.title()} Leaf",
                "role": "service",
                "contract": "service",
                "entry_points": ["validate", "value"],
                "depends_on": [],
                "calls": [],
                "resolves": [],
                "replaces": None,
                "config_keys": [],
                "notes": "Deterministic batch leaf component.",
            },
            {
                "slot_id": application_slot,
                "source": application_source.name,
                "component_id": f"{prefix}_application",
                "display_name": f"{prefix.title()} Application",
                "role": "application",
                "contract": "developer_tool",
                "entry_points": ["validate", "smoke_test", "main"],
                "depends_on": ["expansion_runtime", f"{prefix}_leaf"],
                "calls": [],
                "resolves": [f"{prefix}_leaf"],
                "replaces": None,
                "config_keys": ["DEVPLAYBOOK_ACTIVE_EXPANSIONS"],
                "notes": "Profile-driven batch application component.",
            },
        ],
        "application_profile": {
            "schema_version": 1,
            "profile_id": f"{prefix}-profile",
            "application_name": f"{prefix.title()} Batch Application",
            "configured": True,
            "entry_component": f"{prefix}_application",
            "entry_point": "main",
            "argument_mode": "argv",
            "smoke_test_entry_point": "smoke_test",
            "active_gui": active_gui,
            "disabled_guis": [],
            "strained_modules": ["legacy_database"],
            "active_expansions": [
                "expansion_b_database",
                f"{prefix}_leaf",
                f"{prefix}_application",
            ],
            "active_database_provider": "expansion_b_database",
        },
    }


def test_batch_integration_commits_all_components_once_and_rolls_back_all(
    tmp_path: Path,
) -> None:
    project = create_project(
        tmp_path / "BatchApp",
        project_name="Batch App",
        validate_clone=False,
    )
    leaf_slot, application_slot, rollback_leaf_slot, rollback_application_slot = (
        _available_slots(project, 4)
    )
    leaf, application = _write_sources(project, "batch")
    plan_path = project / "intake" / "batch_plan.json"
    plan_path.write_text(
        json.dumps(
            _plan(
                prefix="batch",
                leaf_slot=leaf_slot,
                application_slot=application_slot,
                leaf_source=leaf,
                application_source=application,
            ),
            indent=2,
        ),
        encoding="utf-8",
    )

    result = _run_manager(
        project,
        "integrate-batch",
        str(plan_path),
        "--no-tests",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "BATCH INTEGRATION SUCCESSFUL: batch_leaf, batch_application" in result.stdout
    assignments = json.loads(
        (project / "expansion" / "assignments.json").read_text(encoding="utf-8")
    )["assignments"]
    assert assignments[leaf_slot]["component_id"] == "batch_leaf"
    assert assignments[application_slot]["component_id"] == "batch_application"
    assert assignments[application_slot]["resolves"] == ["batch_leaf"]

    smoke = subprocess.run(
        [sys.executable, "application_launcher.py", "--smoke-test"],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert smoke.returncode == 0, smoke.stdout + smoke.stderr
    launch = subprocess.run(
        [sys.executable, "application_launcher.py", "x", "y"],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert launch.returncode == 0, launch.stdout + launch.stderr
    assert "BATCH APPLICATION 42 ['x', 'y']" in launch.stdout

    rollback_leaf, rollback_application = _write_sources(project, "rollback")
    rollback_plan = project / "intake" / "rollback_plan.json"
    rollback_document = _plan(
        prefix="rollback",
        leaf_slot=rollback_leaf_slot,
        application_slot=rollback_application_slot,
        leaf_source=rollback_leaf,
        application_source=rollback_application,
    )
    rollback_components = rollback_document["components"]
    assert isinstance(rollback_components, list)
    rollback_components[0]["depends_on"] = ["component_that_does_not_exist"]
    rollback_plan.write_text(
        json.dumps(rollback_document, indent=2),
        encoding="utf-8",
    )
    tracked_paths = (
        project / "expansion" / "bays" / f"{rollback_leaf_slot}.py",
        project / "expansion" / "bays" / f"{rollback_application_slot}.py",
        project / "expansion" / "assignments.json",
        project / "config" / "application_profile.json",
    )
    before = {path: path.read_bytes() for path in tracked_paths}

    failed = _run_manager(
        project,
        "integrate-batch",
        str(rollback_plan),
        "--no-tests",
    )
    assert failed.returncode == 1
    assert "assignment manifest, and application profile were restored" in failed.stderr
    assert {path: path.read_bytes() for path in tracked_paths} == before


def test_batch_assigns_profile_selected_gui_without_editing_builtin_routes(
    tmp_path: Path,
) -> None:
    project = create_project(
        tmp_path / "AssignedGuiApp",
        project_name="Assigned GUI App",
        validate_clone=False,
    )
    leaf_slot, application_slot, gui_slot = _available_slots(project, 3)
    leaf, application = _write_sources(project, "assigned_gui")
    gui_source = project / "intake" / "assigned_gui_route.py"
    gui_source.write_text(
        "def validate() -> bool:\n"
        "    return True\n\n"
        "def initialize() -> dict[str, str]:\n"
        "    return {'state': 'initialized'}\n\n"
        "def start(service_state) -> str:\n"
        "    if 'example_service' not in service_state:\n"
        "        raise RuntimeError('service state is incomplete')\n"
        "    return 'ASSIGNED GUI RAN'\n\n"
        "def shutdown() -> bool:\n"
        "    return True\n",
        encoding="utf-8",
    )
    plan = _plan(
        prefix="assigned_gui",
        leaf_slot=leaf_slot,
        application_slot=application_slot,
        leaf_source=leaf,
        application_source=application,
        active_gui="assigned_gui_route",
    )
    components = plan["components"]
    assert isinstance(components, list)
    components.append(
        {
            "slot_id": gui_slot,
            "source": gui_source.name,
            "component_id": "assigned_gui_route",
            "display_name": "Assigned GUI Route",
            "role": "gui",
            "contract": "gui",
            "entry_points": ["validate", "initialize", "start", "shutdown"],
            "depends_on": [],
            "calls": [],
            "resolves": [],
            "replaces": None,
            "config_keys": ["DEVPLAYBOOK_ACTIVE_GUI"],
            "notes": "Profile-selected GUI owned by an expansion bay.",
        }
    )
    profile = plan["application_profile"]
    assert isinstance(profile, dict)
    active_expansions = profile["active_expansions"]
    assert isinstance(active_expansions, list)
    active_expansions.append("assigned_gui_route")
    plan_path = project / "intake" / "assigned_gui_plan.json"
    plan_path.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    builtin_before = {
        path: path.read_bytes()
        for path in (project / "gui").glob("gui_*.py")
    }

    integrated = _run_manager(
        project,
        "integrate-batch",
        str(plan_path),
        "--no-tests",
    )

    assert integrated.returncode == 0, integrated.stdout + integrated.stderr
    assert {
        path: path.read_bytes()
        for path in (project / "gui").glob("gui_*.py")
    } == builtin_before
    launched = subprocess.run(
        [sys.executable, "main.py"],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert launched.returncode == 0, launched.stdout + launched.stderr
    assert "ASSIGNED GUI RAN" in launched.stdout
