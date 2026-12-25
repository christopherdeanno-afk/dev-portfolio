from __future__ import annotations

from pathlib import Path

import pytest

from config.settings import PROJECT_ROOT
from core.validation import StartupValidationError, run_startup_validation


def test_startup_validation_passes_project_root() -> None:
    assert run_startup_validation(PROJECT_ROOT) is True


def test_startup_validation_fails_missing_structure(tmp_path: Path) -> None:
    with pytest.raises(StartupValidationError):
        run_startup_validation(tmp_path)

