#!/usr/bin/env python3
"""Create a validated ZIP backup of database, config, and optional attachments."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from _shared import add_src_to_path

add_src_to_path()

from python_application_starter_kit.generic_app_engine.backup_restore import (  # noqa: E402
    create_backup,
    inspect_backup,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--attachments", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    application = GenericApplication.from_config(args.config, args.database)
    target = create_backup(application, args.output, attachments_directory=args.attachments)
    print(json.dumps({"backup": str(target), "manifest": inspect_backup(target)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
