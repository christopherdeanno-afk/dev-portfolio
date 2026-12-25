#!/usr/bin/env python3
"""Clear all records from configured entities after explicit confirmation."""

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
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()
    if not args.yes:
        print("REFUSING TO CLEAR DATA: pass --yes to confirm.")
        return 2
    application = GenericApplication.from_config(args.config, args.database)
    application.initialize()
    deleted = {
        entity.name: application.repository(entity.name).clear()
        for entity in application.definition.entities
    }
    print(json.dumps({"deleted": deleted}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
