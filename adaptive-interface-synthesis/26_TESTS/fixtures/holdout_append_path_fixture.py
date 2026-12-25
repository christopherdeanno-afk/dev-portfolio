from __future__ import annotations

import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(prog="holdout-append-path")
parser.add_argument("--source", type=Path, required=True)
parser.add_argument("--label", action="append", default=[])
parser.add_argument("--mode", choices=["json", "lines"], default="json")
args = parser.parse_args()

if not args.source.exists():
    parser.error("source must exist")
if args.mode == "json":
    print(json.dumps({"labels": args.label, "source": args.source.suffix}, sort_keys=True))
else:
    for label in args.label:
        print(label)
