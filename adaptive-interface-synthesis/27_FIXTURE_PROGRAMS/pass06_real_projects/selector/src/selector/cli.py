import argparse
from pathlib import Path

def build_parser():
    parser = argparse.ArgumentParser(prog="selector")
    commands = parser.add_subparsers(dest="command", required=True)
    choose = commands.add_parser("choose", help="Choose an input")
    sources = choose.add_argument_group("Sources", "Select one source")
    mutex = sources.add_mutually_exclusive_group(required=True)
    mutex.add_argument("--text")
    mutex.add_argument("--file", type=Path, help="Existing file")
    choose.add_argument("--repeat", type=int, default=1)
    choose.set_defaults(func=run)
    return parser

def run(args):
    value = args.text if args.text is not None else args.file.read_text(encoding="utf-8")
    print(value * args.repeat)

def main():
    args = build_parser().parse_args()
    return args.func(args)
