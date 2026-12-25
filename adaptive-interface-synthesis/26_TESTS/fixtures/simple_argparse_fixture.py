#!/usr/bin/env python3
import argparse


def main() -> int:
    parser = argparse.ArgumentParser(prog="sample-transformer", description="Transform text deterministically.")
    parser.add_argument("text", help="Text to transform")
    parser.add_argument("--mode", choices=["plain", "reverse"], default="plain", help="Transformation mode")
    parser.add_argument("--repeat", type=int, default=1, help="Number of output repetitions")
    parser.add_argument("--prefix", default="", help="Prefix for each output")
    parser.add_argument("--uppercase", action="store_true", help="Uppercase the transformed text")
    parser.add_argument("--tag", action="count", default=0, help="Add one TAG marker per occurrence")
    args = parser.parse_args()

    value = args.text[::-1] if args.mode == "reverse" else args.text
    if args.uppercase:
        value = value.upper()
    value = ("TAG:" * args.tag) + args.prefix + value
    for _ in range(args.repeat):
        print(value)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
