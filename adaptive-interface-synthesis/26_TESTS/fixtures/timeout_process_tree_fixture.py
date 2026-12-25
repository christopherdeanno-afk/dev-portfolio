#!/usr/bin/env python3
import argparse
import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(prog="timeout-process-tree")
    parser.add_argument("--sentinel", type=Path, required=True)
    parser.add_argument("--child-delay", type=float, default=1.5)
    args = parser.parse_args()
    child_code = (
        "import pathlib,sys,time; "
        "time.sleep(float(sys.argv[2])); "
        "pathlib.Path(sys.argv[1]).write_text('ORPHANED_CHILD_SURVIVED', encoding='utf-8')"
    )
    subprocess.Popen([sys.executable, "-c", child_code, str(args.sentinel), str(args.child_delay)])
    print("PARENT_AND_CHILD_STARTED", flush=True)
    time.sleep(30)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
