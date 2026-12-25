from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_required_handoff_and_product_status_files_exist() -> None:
    required = [
        "START_HERE.md",
        "CURRENT_STATE.md",
        "TODO.md",
        "CONTINUE_WORK.md",
        "WORK_LOG.md",
        "PASS_01_IMPLEMENTATION_REPORT.md",
        "documentation/README.md",
        "scripts/package_release.py",
    ]
    missing = [item for item in required if not (PROJECT_ROOT / item).is_file()]
    assert not missing


def test_no_runtime_database_files_are_tracked() -> None:
    ignored_directories = {
        ".git",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        ".venv",
        "venv",
        "__pycache__",
        "build",
        "dist",
    }
    forbidden = [
        path
        for path in PROJECT_ROOT.rglob("*")
        if (
            path.is_file()
            and path.suffix.lower() in {".sqlite", ".sqlite3", ".db"}
            and not (set(path.relative_to(PROJECT_ROOT).parts) & ignored_directories)
        )
    ]
    assert not forbidden


def test_initialize_database_script_is_functional(tmp_path: Path) -> None:
    config = PROJECT_ROOT / "examples" / "personal_records_manager" / "app_config.json"
    database = tmp_path / "script.sqlite3"
    completed = subprocess.run(
        [
            sys.executable,
            str(PROJECT_ROOT / "scripts" / "initialize_database.py"),
            "--config",
            str(config),
            "--database",
            str(database),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert database.is_file()
    assert "created table record" in completed.stdout
