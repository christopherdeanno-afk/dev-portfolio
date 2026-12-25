from __future__ import annotations

import json
from pathlib import Path

import pytest

import developer_tools.create_project as create_project_module
from developer_tools.create_project import ProjectCreationError, create_project


def _configure_database_application(project: Path) -> None:
    profile_path = project / "config" / "application_profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    profile.update(
        {
            "profile_id": "database-app",
            "configured": True,
            "entry_component": "expansion_b_database",
            "entry_point": "validate",
            "argument_mode": "none",
            "smoke_test_entry_point": "validate",
        }
    )
    profile_path.write_text(
        json.dumps(profile, indent=2) + "\n",
        encoding="utf-8",
    )


def test_create_project_copies_populated_scaffold_and_validates(tmp_path: Path) -> None:
    target = tmp_path / "MyNewApp"
    template_profile = json.loads(
        (create_project_module.TEMPLATE_ROOT / "config" / "application_profile.json").read_text(
            encoding="utf-8"
        )
    )

    created = create_project(target, project_name="My New App", validate_clone=True)

    assert created == target.resolve()
    assert (created / "logic_path.py").is_file()
    assert (created / "expansion" / "bays" / "module_a.py").stat().st_size > 0
    assert (created / "expansion" / "bays" / "module_zz.py").stat().st_size > 0
    assert len(list((created / "expansion" / "bays").glob("module_*.py"))) == 702
    assert (created / "gui" / "gui_reserve_a.py").stat().st_size > 0
    assert (created / "docs" / "playbooks" / "master_software_architecture_playbook.txt").is_file()
    assert "name = \"my-new-app\"" in (created / "pyproject.toml").read_text(encoding="utf-8")
    profile = json.loads(
        (created / "config" / "application_profile.json").read_text(encoding="utf-8")
    )
    assert profile["application_name"] == "My New App"
    assert profile["configured"] is template_profile["configured"]


def test_create_project_refuses_existing_target(tmp_path: Path) -> None:
    target = tmp_path / "Existing"
    target.mkdir()

    with pytest.raises(ProjectCreationError):
        create_project(target, validate_clone=False)


def test_generated_project_can_create_another_renamed_project(tmp_path: Path) -> None:
    first = create_project(
        tmp_path / "First",
        project_name="First Generated App",
        validate_clone=True,
    )

    import subprocess
    import sys

    second = tmp_path / "Second"
    result = subprocess.run(
        [
            sys.executable,
            "developer_tools/create_project.py",
            str(second),
            "--project-name",
            "Second Generated App",
        ],
        cwd=first,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert 'name = "second-generated-app"' in (
        second / "pyproject.toml"
    ).read_text(encoding="utf-8")
    assert (second / "README.md").read_text(encoding="utf-8").startswith(
        "# Second Generated App\n"
    )


def test_configured_clone_runs_application_smoke_test(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    configured_template = create_project(
        tmp_path / "ConfiguredTemplate",
        project_name="Configured Template",
        validate_clone=False,
    )
    _configure_database_application(configured_template)
    monkeypatch.setattr(create_project_module, "TEMPLATE_ROOT", configured_template)

    target = tmp_path / "ConfiguredClone"
    created = create_project_module.create_project(
        target,
        project_name="Configured Clone",
        validate_clone=True,
    )

    assert created == target.resolve()
    assert json.loads(
        (created / "config" / "application_profile.json").read_text(encoding="utf-8")
    )["configured"] is True


def test_broken_configured_clone_is_removed_transactionally(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    broken_template = create_project(
        tmp_path / "BrokenTemplate",
        project_name="Broken Template",
        validate_clone=False,
    )
    _configure_database_application(broken_template)
    bay_path = broken_template / "expansion" / "bays" / "module_b.py"
    source = bay_path.read_text(encoding="utf-8")
    bay_path.write_text(
        source.replace(
            "def validate() -> bool:\n    return True",
            "def validate() -> bool:\n    return False",
            1,
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(create_project_module, "TEMPLATE_ROOT", broken_template)
    target = tmp_path / "RejectedClone"

    with pytest.raises(ProjectCreationError, match="application smoke test failed"):
        create_project_module.create_project(
            target,
            project_name="Rejected Clone",
            validate_clone=True,
        )

    assert not target.exists()
