#!/usr/bin/env python3
"""Export every configured entity to JSON or a directory of CSV files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from _shared import add_src_to_path

add_src_to_path()

from rowfoundry.generic_app_engine.import_export import (  # noqa: E402
    export_csv,
    export_json,
)
from rowfoundry.generic_app_engine.services import (
    GenericApplication,  # noqa: E402
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--format", choices=("json", "csv"), default="json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    application = GenericApplication.from_config(args.config, args.database)
    application.initialize()
    output = (
        export_json(application, args.output)
        if args.format == "json"
        else export_csv(application, args.output)
    )
    print(json.dumps({"exported": str(output), "format": args.format}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
