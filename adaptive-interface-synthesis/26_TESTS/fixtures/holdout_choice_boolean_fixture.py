#!/usr/bin/env python3
import argparse


def main() -> int:
    parser = argparse.ArgumentParser(prog="holdout-choice-boolean")
    parser.add_argument("text")
    parser.add_argument("--style", choices=["lower", "title"], default="lower")
    parser.add_argument("--copies", type=int, default=1)
    parser.add_argument("--loud", action="store_true")
    args = parser.parse_args()

    value = args.text.lower() if args.style == "lower" else args.text.title()
    if args.loud:
        value = value.upper() + "!"
    for _ in range(args.copies):
        print(value)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
