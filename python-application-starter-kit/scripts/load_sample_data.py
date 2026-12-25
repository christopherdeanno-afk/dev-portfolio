#!/usr/bin/env python3
"""Load sample records transactionally with relationship ID remapping."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from _shared import add_src_to_path

add_src_to_path()

from python_application_starter_kit.generic_app_engine.import_export import (  # noqa: E402
    import_mapping,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--database", type=Path)
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Clear all configured entities in dependency-safe order before loading.",
    )
    parser.add_argument(
        "--allow-existing-relationship-ids",
        action="store_true",
        help=(
            "Permit append loads to use numeric relationship IDs already present in "
            "this exact destination database. Disabled by default."
        ),
    )
    args = parser.parse_args()

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit("Sample data must be a JSON object keyed by entity name.")
    application = GenericApplication.from_config(args.config, args.database)
    counts = import_mapping(
        application,
        raw,
        replace=args.replace,
        allow_existing_relationship_ids=args.allow_existing_relationship_ids,
    )
    print(json.dumps({"loaded": counts, "database": str(application.database.path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
