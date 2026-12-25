#!/usr/bin/env python3
"""Write a renamed copy of an application configuration without mutating the source."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

_IDENTIFIER = re.compile(r"^[a-z][a-z0-9_]*$")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--package", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if not _IDENTIFIER.fullmatch(args.package):
        raise SystemExit(
            "Package must be lowercase letters, numbers, and underscores and start with a letter."
        )
    if args.output.exists() and not args.force:
        raise SystemExit(f"Output exists: {args.output}. Pass --force to replace it.")
    raw = json.loads(args.config.read_text(encoding="utf-8"))
    raw["application"]["name"] = args.name
    raw["application"]["package"] = args.package
    raw.pop("_status", None)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    print(f"[DONE] wrote {args.output}")
    print(
        "[NOT DONE] This does not rename existing databases, generated package folders, imports, or deployed applications."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
