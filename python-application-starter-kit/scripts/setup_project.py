#!/usr/bin/env python3
"""Create local runtime directories and optionally initialize an example database."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from _shared import PROJECT_ROOT, add_src_to_path

RUNTIME_DIRS = (
    PROJECT_ROOT / "var" / "data",
    PROJECT_ROOT / "var" / "logs",
    PROJECT_ROOT / "var" / "backups",
    PROJECT_ROOT / "var" / "attachments",
    PROJECT_ROOT / "var" / "exports",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create-env", action="store_true")
    parser.add_argument("--config", type=Path, help="Optionally initialize this application config.")
    parser.add_argument("--database", type=Path)
    args = parser.parse_args()

    for directory in RUNTIME_DIRS:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"[DONE] {directory.relative_to(PROJECT_ROOT)}")
    if args.create_env:
        source = PROJECT_ROOT / ".env.example"
        target = PROJECT_ROOT / ".env"
        if target.exists():
            print("[SKIP] .env already exists")
        else:
            shutil.copyfile(source, target)
            print("[DONE] copied .env.example to ignored local .env")
    if args.config:
        add_src_to_path()
        from python_application_starter_kit.generic_app_engine.services import GenericApplication

        application = GenericApplication.from_config(args.config, args.database)
        for action in application.initialize():
            print(f"[DONE] {action}")
        print(f"[DONE] database: {application.database.path}")
    else:
        print("[INFO] No --config supplied, so no database was initialized.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
