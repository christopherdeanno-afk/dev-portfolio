#!/usr/bin/env python3
"""Import a JSON export file or CSV export directory transactionally."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from _shared import add_src_to_path

add_src_to_path()

from python_application_starter_kit.generic_app_engine.import_export import (  # noqa: E402
    import_csv,
    import_json,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--format", choices=("auto", "json", "csv"), default="auto")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument(
        "--allow-existing-relationship-ids",
        action="store_true",
        help=(
            "Permit append imports to use numeric relationship IDs already present in "
            "this exact destination database. Disabled by default."
        ),
    )
    args = parser.parse_args()

    application = GenericApplication.from_config(args.config, args.database)
    import_format = args.format
    if import_format == "auto":
        import_format = "csv" if args.input.is_dir() else "json"
    counts = (
        import_json(
            application,
            args.input,
            replace=args.replace,
            allow_existing_relationship_ids=args.allow_existing_relationship_ids,
        )
        if import_format == "json"
        else import_csv(
            application,
            args.input,
            replace=args.replace,
            allow_existing_relationship_ids=args.allow_existing_relationship_ids,
        )
    )
    print(json.dumps({"imported": counts, "format": import_format}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
