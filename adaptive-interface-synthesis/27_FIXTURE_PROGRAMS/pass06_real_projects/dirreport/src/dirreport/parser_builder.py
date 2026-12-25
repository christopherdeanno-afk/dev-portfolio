import argparse
import json
from pathlib import Path

def scan(args):
    files = sorted(path.name for path in args.directory.iterdir() if path.is_file())
    args.output.write_text(json.dumps(files), encoding="utf-8")
    print(f"FILES:{len(files)}")

def stats(args):
    count = sum(1 for path in args.directory.rglob("*") if path.is_file())
    print(f"COUNT:{count}")

def build_parser():
    parser = argparse.ArgumentParser(prog="dirreport")
    commands = parser.add_subparsers(dest="command", required=True)
    scan_parser = commands.add_parser("scan", help="Scan a directory")
    scan_parser.add_argument("directory", type=Path, help="Existing directory to scan")
    scan_parser.add_argument("--output", type=Path, required=True, help="Output report file")
    scan_parser.set_defaults(func=scan)
    stats_parser = commands.add_parser("stats", help="Count directory files")
    stats_parser.add_argument("directory", type=Path, help="Existing directory")
    stats_parser.set_defaults(func=stats)
    return parser
