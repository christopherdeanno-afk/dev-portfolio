#!/usr/bin/env python3
"""Restore a validated ZIP backup after explicit destructive confirmation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from _shared import add_src_to_path

add_src_to_path()

from python_application_starter_kit.generic_app_engine.backup_restore import restore_backup  # noqa: E402
from python_application_starter_kit.generic_app_engine.services import GenericApplication  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--attachments", type=Path)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--yes", action="store_true")
    parser.add_argument(
        "--allow-definition-mismatch",
        action="store_true",
        help=(
            "DANGER: allow restore when the backup definition differs from the "
            "current validated configuration. Use only for a reviewed migration."
        ),
    )
    args = parser.parse_args()
    if not args.yes:
        print("REFUSING TO RESTORE: pass --yes to replace the current database.")
        return 2
    application = GenericApplication.from_config(args.config, args.database)
    manifest = restore_backup(
        application,
        args.input,
        attachments_directory=args.attachments,
        allow_definition_mismatch=args.allow_definition_mismatch,
    )
    print(json.dumps({"restored": manifest}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
