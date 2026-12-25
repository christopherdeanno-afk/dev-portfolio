from __future__ import annotations

import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(prog="append-path", description="PASS 05 append and path fixture")
parser.add_argument("--input", type=Path, required=True, help="Existing input file")
parser.add_argument("--include", action="append", default=[], help="Repeatable include token")
parser.add_argument("--format", choices=["json", "lines"], default="json")
parser.add_argument("--uppercase", action="store_true")
args = parser.parse_args()

if not args.input.is_file():
    parser.error("input path must exist")
items = [item.upper() if args.uppercase else item for item in args.include]
if args.format == "json":
    print(json.dumps({"includes": items, "input": args.input.name, "uppercase": args.uppercase}, sort_keys=True))
else:
    for item in items:
        print(item)
