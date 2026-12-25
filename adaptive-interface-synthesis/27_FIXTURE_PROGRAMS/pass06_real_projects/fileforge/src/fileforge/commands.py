import argparse
import json
from pathlib import Path

def transform(args):
    text = args.input.read_text(encoding="utf-8")
    if args.mode == "upper": text = text.upper()
    elif args.mode == "lower": text = text.lower()
    for tag in args.tag:
        text = f"[{tag}]" + text
    args.output.write_text(text, encoding="utf-8")
    print(f"WROTE:{args.output.name}:{len(text)}")
    return 0

def inspect_file(args):
    data = {"name": args.input.name, "bytes": args.input.stat().st_size}
    print(json.dumps(data, sort_keys=True) if args.json else f"{data['name']}:{data['bytes']}")
    return 0

def register_commands(subparsers):
    convert = subparsers.add_parser("transform", help="Transform a text file", description="Transform a text file and write an output file")
    convert.add_argument("input", type=Path, help="Existing input file")
    convert.add_argument("--output", type=Path, required=True, help="Output file to write")
    convert.add_argument("--mode", choices=["upper", "lower", "same"], default="same")
    convert.add_argument("--tag", action="append", default=[], help="Repeatable tag")
    convert.set_defaults(func=transform)
    inspect = subparsers.add_parser("inspect", help="Inspect a file", description="Inspect an existing file")
    inspect.add_argument("input", type=Path, help="Existing input file")
    inspect.add_argument("--json", action="store_true", help="Emit JSON")
    inspect.set_defaults(func=inspect_file)

def build_parser():
    parser = argparse.ArgumentParser(prog="fileforge", description="Multi-file PASS 06 fixture")
    subparsers = parser.add_subparsers(dest="command", required=True)
    register_commands(subparsers)
    return parser
