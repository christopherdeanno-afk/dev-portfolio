#!/usr/bin/env python3
import argparse


def main() -> int:
    parser = argparse.ArgumentParser(prog="defaults-required")
    parser.add_argument("items", nargs="+", help="Items to print")
    parser.add_argument("--name", required=True)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument("--no-cache", dest="cache", action="store_false")
    args = parser.parse_args()
    if not args.quiet:
        print(f"{args.name}:{args.limit}:{args.cache}:" + ",".join(args.items))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
