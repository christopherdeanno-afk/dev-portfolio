import argparse
from pathlib import Path

def parser_factory():
    parser = argparse.ArgumentParser(prog="textbatch", description="Combine repeated text")
    parser.add_argument("--item", action="append", required=True)
    parser.add_argument("--separator", default=",")
    parser.add_argument("--output", type=Path, required=True, help="Output file")
    return parser

def main():
    args = parser_factory().parse_args()
    value = args.separator.join(args.item)
    args.output.write_text(value, encoding="utf-8")
    print(value)
    return 0
