#!/usr/bin/env python3
import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(prog="grouped-transformer", description="Transform text from exactly one input source.")
    input_group = parser.add_argument_group("Input source", "Choose text or a file.")
    source = input_group.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="Literal text to transform")
    source.add_argument("--file", type=Path, help="UTF-8 file to read")

    output_group = parser.add_argument_group("Output options", "Control rendering.")
    output_group.add_argument("--format", choices=["plain", "json"], default="plain")
    output_group.add_argument("--repeat", type=int, default=1)
    output_group.add_argument("--uppercase", action="store_true")
    parser.add_argument("--prefix", default="")
    args = parser.parse_args()

    value = args.text if args.text is not None else args.file.read_text(encoding="utf-8")
    value = value.strip()
    if args.uppercase:
        value = value.upper()
    value = args.prefix + value
    rendered = value if args.format == "plain" else '{"value": ' + repr(value).replace("'", '"') + "}"
    for _ in range(args.repeat):
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
