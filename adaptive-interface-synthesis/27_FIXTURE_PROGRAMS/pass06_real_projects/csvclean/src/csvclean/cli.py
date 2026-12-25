import argparse
from pathlib import Path

def build_parser():
    parser = argparse.ArgumentParser(prog="csvclean", description="Clean delimited text")
    parser.add_argument("input", type=Path, help="Existing input file")
    parser.add_argument("--output", type=Path, required=True, help="Output file")
    parser.add_argument("--delimiter", choices=[",", "|", ";"], default=",")
    parser.add_argument("--drop-empty", action="store_true")
    return parser

def main():
    args = build_parser().parse_args()
    lines = args.input.read_text(encoding="utf-8").splitlines()
    if args.drop_empty:
        lines = [line for line in lines if line.strip()]
    rows = [args.delimiter.join(part.strip() for part in line.split(args.delimiter)) for line in lines]
    args.output.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"ROWS:{len(rows)}")
    return 0
