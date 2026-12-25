import argparse
import hashlib
from pathlib import Path

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run_hash(args):
    value = digest(args.input)
    if args.output:
        args.output.write_text(value + "\n", encoding="utf-8")
    print(value)

def run_compare(args):
    same = digest(args.left) == digest(args.right)
    print("SAME" if same else "DIFFERENT")
    return 0 if same else 1

def build_parser():
    parser = argparse.ArgumentParser(prog="checksum-tool", description="Hash and compare files")
    commands = parser.add_subparsers(dest="command", required=True)
    hash_parser = commands.add_parser("hash", help="Hash a file")
    hash_parser.add_argument("input", type=Path, help="Existing input file")
    hash_parser.add_argument("--output", type=Path, help="Output checksum file")
    hash_parser.set_defaults(func=run_hash)
    compare = commands.add_parser("compare", help="Compare files")
    compare.add_argument("left", type=Path, help="Existing left file")
    compare.add_argument("right", type=Path, help="Existing right file")
    compare.set_defaults(func=run_compare)
    return parser

def main():
    args = build_parser().parse_args()
    return args.func(args)

if __name__ == "__main__":
    raise SystemExit(main())
