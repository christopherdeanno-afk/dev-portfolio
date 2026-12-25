from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from python_application_starter_kit.template_builder.cli import main
from python_application_starter_kit.template_builder.generator import generate_application

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG = PROJECT_ROOT / "examples" / "personal_records_manager" / "app_config.json"


def test_dry_run_validates_without_generating(tmp_path: Path, capsys: object) -> None:
    output = tmp_path / "generated"
    result = main(["--config", str(CONFIG), "--dry-run", "--output", str(output)])
    captured = capsys.readouterr()  # type: ignore[attr-defined]
    assert result == 0
    assert '"valid": true' in captured.out
    assert not output.exists()


def test_generator_creates_runnable_standalone_project(tmp_path: Path) -> None:
    output = tmp_path / "generated"
    result = generate_application(CONFIG, output)
    assert result["file_count"] > 10
    assert (output / "src" / "python_application_starter_kit" / "cli.py").is_file()
    assert (output / "run.py").is_file()

    initialized = subprocess.run(
        [sys.executable, str(output / "run.py"), "init-db"],
        cwd=output,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert initialized.returncode == 0, initialized.stderr
    created = subprocess.run(
        [
            sys.executable,
            str(output / "run.py"),
            "create",
            "record",
            "--data",
            '{"title":"Generated app works","status":"active"}',
        ],
        cwd=output,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert created.returncode == 0, created.stderr
    assert "Generated app works" in created.stdout


def test_generated_project_installs_and_uses_user_data_directory(tmp_path: Path) -> None:
    import os

    output = tmp_path / "generated-installable"
    site = tmp_path / "site"
    data = tmp_path / "user-data"
    generate_application(CONFIG, output)

    installed = subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--no-build-isolation",
            "--no-deps",
            "--quiet",
            "--target",
            str(site),
            str(output),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert installed.returncode == 0, installed.stderr

    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(site)
    environment["XDG_DATA_HOME"] = str(data)
    initialized = subprocess.run(
        [sys.executable, "-m", "personal_records_manager", "init-db"],
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
        env=environment,
    )
    assert initialized.returncode == 0, initialized.stderr
    assert (
        data
        / "personal_records_manager"
        / "personal_records_manager.sqlite3"
    ).is_file()


def test_generated_relationship_application_enforces_constraints(tmp_path: Path) -> None:
    relationship_config = (
        PROJECT_ROOT / "examples" / "inventory_and_lending" / "app_config.json"
    )
    output = tmp_path / "generated-relationships"
    generate_application(relationship_config, output)

    commands = [
        [sys.executable, str(output / "run.py"), "init-db"],
        [
            sys.executable,
            str(output / "run.py"),
            "create",
            "item",
            "--data",
            '{"name":"Generated item","serial_number":"GEN-1","status":"available"}',
        ],
        [
            sys.executable,
            str(output / "run.py"),
            "create",
            "borrower",
            "--data",
            '{"name":"Generated borrower","email":"generated@example.com"}',
        ],
        [
            sys.executable,
            str(output / "run.py"),
            "create",
            "loan",
            "--data",
            '{"item_id":1,"borrower_id":1,"due_date":"2026-08-30"}',
        ],
    ]
    for command in commands:
        completed = subprocess.run(
            command,
            cwd=output,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        assert completed.returncode == 0, completed.stdout + completed.stderr

    blocked = subprocess.run(
        [
            sys.executable,
            str(output / "run.py"),
            "delete",
            "item",
            "1",
            "--yes",
        ],
        cwd=output,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert blocked.returncode == 1
    assert "RELATIONSHIP_DELETE_RESTRICTED" in blocked.stderr


def test_generated_application_supports_attachment_cli(tmp_path: Path) -> None:
    output = tmp_path / "generated-attachments"
    generate_application(CONFIG, output)
    commands = [
        [sys.executable, str(output / "run.py"), "init-db"],
        [
            sys.executable,
            str(output / "run.py"),
            "create",
            "record",
            "--data",
            '{"title":"Generated attachment","status":"active"}',
        ],
    ]
    for command in commands:
        completed = subprocess.run(
            command,
            cwd=output,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        assert completed.returncode == 0, completed.stdout + completed.stderr

    source = tmp_path / "generated.txt"
    source.write_text("generated binary", encoding="utf-8")
    attached = subprocess.run(
        [
            sys.executable,
            str(output / "run.py"),
            "attach",
            "record",
            "1",
            str(source),
            "--field",
            "document",
        ],
        cwd=output,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert attached.returncode == 0, attached.stdout + attached.stderr
    assert '"field_name": "document"' in attached.stdout
    assert (output / "var" / "attachments" / "objects").is_dir()
