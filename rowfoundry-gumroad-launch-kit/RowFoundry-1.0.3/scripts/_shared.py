"""Shared helpers for project utility scripts."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"


def add_src_to_path() -> None:
    src = str(SRC_ROOT)
    if src not in sys.path:
        sys.path.insert(0, src)


def not_implemented(command: str, remaining: str) -> int:
    print("=" * 72, file=sys.stderr)
    print(f"NOT IMPLEMENTED: {command}", file=sys.stderr)
    print("=" * 72, file=sys.stderr)
    print(remaining, file=sys.stderr)
    print("See TODO.md and CURRENT_STATE.md.", file=sys.stderr)
    return 2
