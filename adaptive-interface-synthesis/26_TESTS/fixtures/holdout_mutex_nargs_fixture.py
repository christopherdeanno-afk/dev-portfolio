#!/usr/bin/env python3
import argparse
import json


def main() -> int:
    parser = argparse.ArgumentParser(prog="holdout-mutex-nargs")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text")
    source.add_argument("--number", type=int)
    parser.add_argument("--coords", nargs=2, type=int, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    source_value = args.text if args.text is not None else str(args.number)
    payload = {"source": source_value, "coords": args.coords}
    if args.json:
        print(json.dumps(payload, sort_keys=True))
    else:
        print(f"{source_value}:{args.coords[0]},{args.coords[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
