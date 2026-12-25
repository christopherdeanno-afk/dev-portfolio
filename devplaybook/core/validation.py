"""Startup validation that does not start business workflows."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import sys

from config.settings import PROJECT_ROOT


REQUIRED_DIRECTORIES = (
    "config",
    "core",
    "debugger",
    "developer_tools",
    "expansion",
    "gui",
    "intake",
    "logs",
    "services",
    "strainer",
    "tests",
)
REQUIRED_FILES = (
    "main.py",
    "application_launcher.py",
    "logic_path.py",
    "pyproject.toml",
    "README.md",
    "config/__init__.py",
    "config/settings.py",
    "config/application_profile.py",
    "config/application_profile.json",
    "config/component_contracts.json",
    "core/contracts.py",
    "core/project_contracts.py",
    "core/file_lock.py",
    "core/lifecycle_plan.py",
    "core/startup.py",
    "debugger/__init__.py",
    "debugger/debugger.py",
    "debugger/traceback_handler.py",
    "developer_tools/atomic_code_editor.py",
    "expansion/__init__.py",
    "expansion/registry.py",
    "expansion/runtime.py",
    "expansion/assignments.json",
    "expansion/bays/__init__.py",
    "expansion/bays/module_a.py",
    "expansion/bays/module_b.py",
    "expansion/bays/module_zz.py",
    "gui/router.py",
    "services/service_manager.py",
    "services/database_service.py",
    "developer_tools/component_manager.py",
    "strainer/__init__.py",
)
REQUIRED_PACKAGES = (
    "config",
    "core",
    "debugger",
    "developer_tools",
    "expansion",
    "expansion/bays",
    "gui",
    "services",
    "strainer",
)
REQUIRED_STDLIB_MODULES = (
    "argparse",
    "dataclasses",
    "hashlib",
    "json",
    "pathlib",
    "tempfile",
    "traceback",
    "typing",
)
MINIMUM_PYTHON = (3, 10)


class StartupValidationError(RuntimeError):
    """Raised when startup prerequisites are missing."""


def require_true_result(
    result: object,
    *,
    component_id: str,
    operation: str,
) -> bool:
    """Reject a required operation that returns anything except literal True."""
    if result is not True:
        raise RuntimeError(
            f'component "{component_id}" {operation} returned {result!r}; expected True'
        )
    return True


def validate() -> bool:
    run_startup_validation()
    return True


def run_startup_validation(root: Path | None = None) -> bool:
    base = root or PROJECT_ROOT
    _validate_python_version()
    for relative in REQUIRED_DIRECTORIES:
        path = base / relative
        if not path.is_dir():
            raise StartupValidationError(f"required directory missing: {path}")
    for relative in REQUIRED_FILES:
        path = base / relative
        if not path.is_file():
            raise StartupValidationError(f"required file missing: {path}")
    for package in REQUIRED_PACKAGES:
        path = base / package / "__init__.py"
        if not path.is_file():
            raise StartupValidationError(f"required package initializer missing: {path}")
    for module_name in REQUIRED_STDLIB_MODULES:
        if importlib.util.find_spec(module_name) is None:
            raise StartupValidationError(f"required Python module unavailable: {module_name}")
    _validate_writable_directory(base / "logs")
    return True


def _validate_python_version() -> None:
    if sys.version_info < MINIMUM_PYTHON:
        required = ".".join(str(part) for part in MINIMUM_PYTHON)
        current = ".".join(str(part) for part in sys.version_info[:3])
        raise StartupValidationError(
            f"Python {required}+ is required; running {current}"
        )


def _validate_writable_directory(path: Path) -> None:
    if not os.access(path, os.W_OK):
        raise StartupValidationError(f"required directory is not writable: {path}")
