import argparse
import json
from pathlib import Path

def build_parser():
    parser = argparse.ArgumentParser(prog="jsonsmith", description="Summarize one JSON file")
    parser.add_argument("input", type=Path, help="Existing JSON input file")
    parser.add_argument("--pretty", action="store_true")
    return parser

def main():
    args = build_parser().parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    result = {"keys": sorted(data), "count": len(data)}
    print(json.dumps(result, indent=2 if args.pretty else None, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
