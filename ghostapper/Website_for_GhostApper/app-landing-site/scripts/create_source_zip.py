#!/usr/bin/env python3
"""Create a source-only zip for AI/contractor handoff."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import datetime

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "release"
STAMP = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
OUT = OUT_DIR / f"app-landing-site-source-{STAMP}.zip"

EXCLUDE_DIRS = {
    "node_modules", "dist", ".astro", ".vite", "coverage", "logs",
    ".git", "release", "__pycache__"
}
EXCLUDE_SUFFIXES = {".zip", ".log", ".sqlite", ".db"}
EXCLUDE_FILES = {".env", ".DS_Store"}

def should_include(path: Path) -> bool:
    rel_parts = path.relative_to(ROOT).parts
    if any(part in EXCLUDE_DIRS for part in rel_parts):
        return False
    if path.name in EXCLUDE_FILES:
        return False
    if path.suffix in EXCLUDE_SUFFIXES:
        return False
    return True

def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    with ZipFile(OUT, "w", ZIP_DEFLATED) as zf:
        for path in ROOT.rglob("*"):
            if path.is_file() and should_include(path):
                zf.write(path, path.relative_to(ROOT.parent))
    print(f"Created source-only zip: {OUT}")

if __name__ == "__main__":
    main()
