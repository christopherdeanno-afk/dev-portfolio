from __future__ import annotations

import argparse
import json

parser = argparse.ArgumentParser(prog="metamorphic-numeric")
parser.add_argument("--value", type=int, required=True)
parser.add_argument("--offset", type=int, default=0)
parser.add_argument("--format", choices=["text", "json"], default="text")
args = parser.parse_args()
result = args.value + args.offset
if args.format == "json":
    print(json.dumps({"result": result, "value": args.value}, sort_keys=True))
else:
    print(result)
