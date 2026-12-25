#!/usr/bin/env python3
"""Build a wheel and prove it installs and runs in a clean virtual environment."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

from _shared import PROJECT_ROOT


def _run(
    command: list[str],
    *,
    cwd: Path,
    environment: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    print(f"[RUN] {' '.join(command)}")
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    if completed.stdout:
        print(completed.stdout.rstrip())
    if completed.stderr:
        print(completed.stderr.rstrip(), file=sys.stderr)
    if completed.returncode != 0:
        raise RuntimeError(
            f"command failed with exit code {completed.returncode}: {' '.join(command)}"
        )
    return completed



def _run_expect_failure(
    command: list[str],
    *,
    cwd: Path,
    required_text: str,
) -> None:
    print(f"[RUN EXPECTED FAILURE] {' '.join(command)}")
    completed = subprocess.run(
        command, cwd=cwd, capture_output=True, text=True, check=False, timeout=120
    )
    if completed.stdout:
        print(completed.stdout.rstrip())
    if completed.stderr:
        print(completed.stderr.rstrip(), file=sys.stderr)
    combined = completed.stdout + completed.stderr
    if completed.returncode == 0:
        raise RuntimeError("command unexpectedly succeeded: " + " ".join(command))
    if required_text not in combined:
        raise RuntimeError(
            f"expected failure text {required_text!r} was absent from: {' '.join(command)}"
        )

def _venv_python(environment_dir: Path) -> Path:
    if os.name == "nt":
        return environment_dir / "Scripts" / "python.exe"
    return environment_dir / "bin" / "python"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=PROJECT_ROOT,
        help="Project source directory to build and install.",
    )
    args = parser.parse_args()
    source = args.source.resolve()

    if not (source / "pyproject.toml").is_file():
        print(f"[FAIL] pyproject.toml not found under {source}", file=sys.stderr)
        return 2

    try:
        with tempfile.TemporaryDirectory(prefix="python-app-kit-isolated-") as temp_name:
            temp = Path(temp_name)
            wheelhouse = temp / "wheelhouse"
            wheelhouse.mkdir()
            _run(
                [
                    sys.executable,
                    "-m",
                    "pip",
                    "wheel",
                    "--no-build-isolation",
                    "--no-deps",
                    "--wheel-dir",
                    str(wheelhouse),
                    str(source),
                ],
                cwd=source,
            )
            wheels = sorted(wheelhouse.glob("*.whl"))
            if len(wheels) != 1:
                raise RuntimeError(f"expected one wheel, found {len(wheels)}")

            environment_dir = temp / "venv"
            venv.EnvBuilder(with_pip=True, clear=True).create(environment_dir)
            python = _venv_python(environment_dir)
            _run(
                [
                    str(python),
                    "-m",
                    "pip",
                    "install",
                    "--no-index",
                    "--no-deps",
                    str(wheels[0]),
                ],
                cwd=temp,
            )

            _run(
                [
                    str(python),
                    "-c",
                    (
                        "import python_application_starter_kit as package; "
                        "print(package.__version__)"
                    ),
                ],
                cwd=temp,
            )
            _run(
                [str(python), "-m", "python_application_starter_kit", "doctor"],
                cwd=temp,
            )
            _run(
                [str(python), "-m", "python_application_starter_kit", "status"],
                cwd=temp,
            )

            config = source / "examples" / "personal_records_manager" / "app_config.json"
            database = temp / "isolated.sqlite3"
            _run(
                [
                    str(python),
                    "-m",
                    "python_application_starter_kit",
                    "init-db",
                    "--config",
                    str(config),
                    "--database",
                    str(database),
                ],
                cwd=temp,
            )
            if not database.is_file():
                raise RuntimeError("installed CLI did not create the SQLite database")

            installed_base = [str(python), "-m", "python_application_starter_kit"]
            installed_runtime = [
                "--config",
                str(config),
                "--database",
                str(database),
            ]
            _run(
                installed_base
                + [
                    "create",
                    *installed_runtime,
                    "record",
                    "--data",
                    '{"title":"Installed attachment record","status":"active"}',
                ],
                cwd=temp,
            )
            installed_file = temp / "installed-attachment.txt"
            installed_file.write_text("installed attachment", encoding="utf-8")
            _run(
                installed_base
                + [
                    "attach",
                    *installed_runtime,
                    "record",
                    "1",
                    str(installed_file),
                    "--field",
                    "document",
                ],
                cwd=temp,
            )
            _run(
                installed_base + ["verify-attachments", *installed_runtime],
                cwd=temp,
            )
            if not (temp / "attachments" / "objects").is_dir():
                raise RuntimeError("installed CLI did not create attachment object storage")

            installed_backup = temp / "installed-backup.zip"
            _run(
                installed_base
                + [
                    "backup",
                    *installed_runtime,
                    "--output",
                    str(installed_backup),
                ],
                cwd=temp,
            )
            _run(
                installed_base
                + [
                    "inspect-backup",
                    "--input",
                    str(installed_backup),
                ],
                cwd=temp,
            )
            _run(
                installed_base
                + [
                    "delete",
                    *installed_runtime,
                    "record",
                    "1",
                    "--yes",
                ],
                cwd=temp,
            )
            _run(
                installed_base
                + [
                    "restore",
                    *installed_runtime,
                    "--input",
                    str(installed_backup),
                    "--yes",
                ],
                cwd=temp,
            )
            _run(
                installed_base + ["verify-attachments", *installed_runtime],
                cwd=temp,
            )

            relationship_config = (
                source / "examples" / "inventory_and_lending" / "app_config.json"
            )
            relationship_database = temp / "isolated-relationships.sqlite3"
            base = [
                str(python),
                "-m",
                "python_application_starter_kit",
            ]
            runtime = [
                "--config",
                str(relationship_config),
                "--database",
                str(relationship_database),
            ]
            _run(base + ["init-db", *runtime], cwd=temp)
            _run(
                base
                + [
                    "create",
                    *runtime,
                    "item",
                    "--data",
                    '{"name":"Installed item","serial_number":"INST-1","status":"available"}',
                ],
                cwd=temp,
            )
            _run(
                base
                + [
                    "create",
                    *runtime,
                    "borrower",
                    "--data",
                    '{"name":"Installed borrower","email":"installed@example.com"}',
                ],
                cwd=temp,
            )
            _run(
                base
                + [
                    "create",
                    *runtime,
                    "loan",
                    "--data",
                    '{"item_id":1,"borrower_id":1,"due_date":"2026-08-30"}',
                ],
                cwd=temp,
            )
            _run_expect_failure(
                base + ["delete", *runtime, "item", "1", "--yes"],
                cwd=temp,
                required_text="RELATIONSHIP_DELETE_RESTRICTED",
            )

            append_import = temp / "append-existing-ids.json"
            append_import.write_text(
                json.dumps(
                    {
                        "format": "python-application-starter-kit-export-v1",
                        "application": {
                            "name": "Inventory and Lending",
                            "package": "inventory_and_lending",
                            "schema_version": 1,
                        },
                        "entities": {
                            "item": [],
                            "borrower": [],
                            "loan": [
                                {
                                    "_id": 900,
                                    "item_id": 1,
                                    "borrower_id": 1,
                                    "due_date": "2026-09-01",
                                }
                            ],
                        },
                    }
                ),
                encoding="utf-8",
            )
            _run_expect_failure(
                base + ["import", *runtime, "--input", str(append_import)],
                cwd=temp,
                required_text="--allow-existing-relationship-ids",
            )
            _run(
                base
                + [
                    "import",
                    *runtime,
                    "--input",
                    str(append_import),
                    "--allow-existing-relationship-ids",
                ],
                cwd=temp,
            )
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print("=" * 78, file=sys.stderr)
        print("ISOLATED INSTALL VERIFICATION FAILED", file=sys.stderr)
        print("=" * 78, file=sys.stderr)
        print(str(exc), file=sys.stderr)
        return 1

    print("=" * 78)
    print("ISOLATED WHEEL INSTALL VERIFIED")
    print("=" * 78)
    print("DONE: wheel installed cleanly; CLI enforced relationships, attachment storage/integrity, backup format v3 restore, and safe append-import defaults.")
    print("NOT PROVEN: every operating system, Python build, installer format, or buyer machine.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
