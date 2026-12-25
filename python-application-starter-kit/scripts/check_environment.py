#!/usr/bin/env python3
"""Check prerequisites for running and developing the starter kit."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sqlite3
import sys

from _shared import PROJECT_ROOT


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", dest="json_output")
    args = parser.parse_args()

    checks = {
        "python_version": platform.python_version(),
        "python_3_11_or_newer": sys.version_info >= (3, 11),
        "sqlite_version": sqlite3.sqlite_version,
        "project_root_exists": PROJECT_ROOT.is_dir(),
        "pyproject_exists": (PROJECT_ROOT / "pyproject.toml").is_file(),
        "src_exists": (PROJECT_ROOT / "src").is_dir(),
        "project_root_writable": os.access(PROJECT_ROOT, os.W_OK),
    }
    ok = all(
        value
        for key, value in checks.items()
        if key not in {"python_version", "sqlite_version"}
    )

    if args.json_output:
        print(json.dumps({"ok": ok, "checks": checks}, indent=2))
    else:
        print("=" * 72)
        print("PYTHON APPLICATION STARTER KIT ENVIRONMENT CHECK")
        print("=" * 72)
        for key, value in checks.items():
            print(f"{key}: {value}")
        print(f"RESULT: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
