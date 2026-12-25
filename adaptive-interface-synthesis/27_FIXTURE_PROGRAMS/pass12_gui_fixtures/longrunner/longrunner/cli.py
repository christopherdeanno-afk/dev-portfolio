from __future__ import annotations

import argparse
import time


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ais-pass12-longrunner")
    parser.add_argument("--steps", type=int, default=50)
    parser.add_argument("--delay", type=float, default=0.1)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    for index in range(args.steps):
        print(f"STEP:{index + 1}", flush=True)
        time.sleep(args.delay)
    print("COMPLETE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
