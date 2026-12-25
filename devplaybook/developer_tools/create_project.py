"""Create a new project folder from the DevPlaybook scaffold."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


TEMPLATE_ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_NAMES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    ".devplaybook_data",
}
EXCLUDED_SUFFIXES = (".pyc", ".pyo")
REQUIRED_CLONE_FILES = (
    ".gitignore",
    "Makefile",
    "README.md",
    "main.py",
    "logic_path.py",
    "application_launcher.py",
    "pyproject.toml",
    "core/file_lock.py",
    "core/lifecycle_plan.py",
    "config/application_profile.py",
    "config/application_profile.json",
    "config/component_contracts.json",
    "core/project_contracts.py",
    "developer_tools/atomic_code_editor.py",
    "developer_tools/component_manager.py",
    "developer_tools/create_project.py",
    "expansion/registry.py",
    "expansion/assignments.json",
    "expansion/bays/__init__.py",
    "expansion/bays/module_a.py",
    "expansion/bays/module_b.py",
    "expansion/bays/module_zz.py",
    "intake/.gitkeep",
    "gui/gui_primary.py",
    "gui/gui_reserve_a.py",
    "gui/gui_reserve_b.py",
    "gui/gui_reserve_c.py",
    "services/database_service.py",
    "docs/architecture_semantics.md",
    "docs/module_development_workflow.md",
    "docs/playbooks/README.md",
    "docs/playbooks/master_software_architecture_playbook.txt",
    "docs/playbooks/logic_path_master_implementation_playbook.txt",
    "docs/playbooks/atomic_code_editor_master_implementation_playbook.txt",
)


class ProjectCreationError(RuntimeError):
    """Raised when the scaffold cannot be copied or validated."""


def validate() -> bool:
    for relative in REQUIRED_CLONE_FILES:
        path = TEMPLATE_ROOT / relative
        if not path.is_file():
            raise ProjectCreationError(f"template required file missing: {path}")
    return True


def create_project(
    target: Path,
    *,
    project_name: str | None = None,
    validate_clone: bool = True,
) -> Path:
    validate()
    destination = target.expanduser().resolve()
    if destination == TEMPLATE_ROOT or TEMPLATE_ROOT in destination.parents:
        raise ProjectCreationError(
            f"target must not be inside the template project: {destination}"
        )
    if destination.exists():
        raise ProjectCreationError(f"target already exists: {destination}")
    try:
        shutil.copytree(TEMPLATE_ROOT, destination, ignore=_ignore_generated)
        _apply_project_name(destination, project_name or destination.name)
        _verify_clone(destination)
        if validate_clone:
            _run_clone_validation(destination)
    except BaseException as creation_error:
        try:
            if destination.exists():
                shutil.rmtree(destination)
        except BaseException as cleanup_error:
            raise ProjectCreationError(
                f"project creation failed and incomplete clone cleanup failed: {destination}"
            ) from cleanup_error
        raise creation_error
    return destination


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a project from DevPlaybook.")
    parser.add_argument("target", help="new project directory to create")
    parser.add_argument("--project-name", help="display/project name for README and pyproject")
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="copy only; do not run logic_path validation in the new folder",
    )
    args = parser.parse_args(argv)
    try:
        created = create_project(
            Path(args.target),
            project_name=args.project_name,
            validate_clone=not args.no_validate,
        )
    except Exception as exc:
        print("=" * 60, file=sys.stderr)
        print("PROJECT CREATION FAILED", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"PROJECT CREATED: {created}")
    return 0


def _ignore_generated(directory: str, names: list[str]) -> set[str]:
    ignored: set[str] = set()
    if Path(directory).resolve() == TEMPLATE_ROOT / "intake":
        return {name for name in names if name != ".gitkeep"}
    for name in names:
        if name in EXCLUDED_NAMES:
            ignored.add(name)
        elif name.endswith(".egg-info"):
            ignored.add(name)
        elif name.endswith(EXCLUDED_SUFFIXES):
            ignored.add(name)
        elif name.endswith(".atomic_lock") or ".atomic_tmp_" in name:
            ignored.add(name)
        elif name == ".assignments.lock" or ".component_tmp_" in name:
            ignored.add(name)
    return ignored


def _apply_project_name(destination: Path, project_name: str) -> None:
    normalized = _normalize_package_name(project_name)
    pyproject = destination / "pyproject.toml"
    readme = destination / "README.md"
    pyproject_text = pyproject.read_text(encoding="utf-8")
    pyproject_text = _replace_pyproject_name(pyproject_text, normalized)
    pyproject.write_text(pyproject_text, encoding="utf-8")

    readme_text = readme.read_text(encoding="utf-8")
    if re.search(r"^# .+$", readme_text, flags=re.MULTILINE) is None:
        raise ProjectCreationError(f"README has no top-level heading: {readme}")
    readme_text = re.sub(
        r"^# .+$",
        f"# {project_name}",
        readme_text,
        count=1,
        flags=re.MULTILINE,
    )
    readme.write_text(readme_text, encoding="utf-8")

    profile_path = destination / "config" / "application_profile.json"
    try:
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ProjectCreationError(
            f"cannot update cloned application profile: {profile_path}"
        ) from exc
    if not isinstance(profile, dict) or not isinstance(profile.get("application_name"), str):
        raise ProjectCreationError(
            f"cloned application profile has no application_name: {profile_path}"
        )
    profile["application_name"] = project_name
    profile_path.write_text(
        json.dumps(profile, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )


def _replace_pyproject_name(text: str, normalized_name: str) -> str:
    lines = text.splitlines(keepends=True)
    in_project_section = False
    replaced = False
    for index, line in enumerate(lines):
        section = re.match(r"^\s*\[([^]]+)]\s*$", line)
        if section:
            in_project_section = section.group(1) == "project"
            continue
        if in_project_section and re.match(r'^\s*name\s*=\s*"[^"]*"\s*$', line):
            newline = "\n" if line.endswith("\n") else ""
            lines[index] = f'name = "{normalized_name}"{newline}'
            replaced = True
            break
    if not replaced:
        raise ProjectCreationError('pyproject.toml is missing [project] name = "..."')
    return "".join(lines)


def _verify_clone(destination: Path) -> None:
    for relative in REQUIRED_CLONE_FILES:
        path = destination / relative
        if not path.is_file():
            raise ProjectCreationError(f"clone required file missing: {path}")
        if path.stat().st_size == 0:
            raise ProjectCreationError(f"clone required file is empty: {path}")


def _run_clone_validation(destination: Path) -> None:
    clean_environment = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("DEVPLAYBOOK_")
    }
    clean_environment["PYTHONDONTWRITEBYTECODE"] = "1"
    result = subprocess.run(
        [sys.executable, "logic_path.py", "--validate"],
        cwd=destination,
        text=True,
        capture_output=True,
        check=False,
        env=clean_environment,
    )
    if result.returncode != 0:
        raise ProjectCreationError(
            "clone logic_path validation failed\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )
    profile_path = destination / "config" / "application_profile.json"
    try:
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ProjectCreationError(
            f"cannot inspect cloned application profile: {profile_path}"
        ) from exc
    if not isinstance(profile, dict) or not isinstance(profile.get("configured"), bool):
        raise ProjectCreationError(
            f"cloned application profile has no boolean configured field: {profile_path}"
        )
    if not profile["configured"]:
        return
    smoke = subprocess.run(
        [sys.executable, "application_launcher.py", "--smoke-test"],
        cwd=destination,
        text=True,
        capture_output=True,
        check=False,
        env=clean_environment,
    )
    if smoke.returncode != 0:
        raise ProjectCreationError(
            "configured clone application smoke test failed\n"
            f"STDOUT:\n{smoke.stdout}\n"
            f"STDERR:\n{smoke.stderr}"
        )


def _normalize_package_name(project_name: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_.-]+", "-", project_name.strip()).strip("-._")
    if not normalized:
        raise ProjectCreationError("project_name must contain at least one valid character")
    return normalized.lower()


if __name__ == "__main__":
    raise SystemExit(main())
