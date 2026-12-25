#!/usr/bin/env python3
"""Initialize or safely add missing columns to an application's SQLite database."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from _shared import add_src_to_path

add_src_to_path()

from python_application_starter_kit.generic_app_engine.services import GenericApplication  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--database", type=Path)
    args = parser.parse_args()
    application = GenericApplication.from_config(args.config, args.database)
    actions = application.initialize()
    print(json.dumps({"database": str(application.database.path), "actions": actions}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
