import argparse
from pathlib import Path

def filter_logs(args):
    lines = args.input.read_text(encoding="utf-8").splitlines()
    for term in args.contains:
        lines = [line for line in lines if term in line]
    args.output.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    print(f"MATCHES:{len(lines)}")

def stats(args):
    lines = args.input.read_text(encoding="utf-8").splitlines()
    print(f"LINES:{len(lines)}")

def build_parser():
    parser = argparse.ArgumentParser(prog="logfilter")
    commands = parser.add_subparsers(dest="command", required=True)
    filt = commands.add_parser("filter", help="Filter log lines")
    filt.add_argument("input", type=Path, help="Existing log file")
    filt.add_argument("--output", type=Path, required=True, help="Output filtered file")
    filt.add_argument("--contains", action="append", required=True, help="Required text, repeatable")
    filt.set_defaults(func=filter_logs)
    count = commands.add_parser("stats", help="Count log lines")
    count.add_argument("input", type=Path, help="Existing log file")
    count.set_defaults(func=stats)
    return parser
