"""Generate a standalone, runnable application project from a JSON definition."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from python_application_starter_kit.generic_app_engine.configuration import ConfigurationError
from python_application_starter_kit.template_builder.generator import (
    GenerationError,
    generate_application,
)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python-app-template-builder", description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and show the intended target without writing files.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.dry_run:
        from python_application_starter_kit.generic_app_engine.configuration import (
            load_application_definition,
        )

        try:
            definition = load_application_definition(args.config)
        except ConfigurationError as exc:
            print(f"INVALID CONFIG: {exc}", file=sys.stderr)
            return 1
        print(
            json.dumps(
                {
                    "valid": True,
                    "application": definition.name,
                    "package": definition.package,
                    "output": str(args.output.resolve()),
                    "will_replace_existing": bool(args.force),
                },
                indent=2,
            )
        )
        return 0
    try:
        result = generate_application(args.config, args.output, force=args.force)
    except (ConfigurationError, GenerationError) as exc:
        print(f"GENERATION FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
