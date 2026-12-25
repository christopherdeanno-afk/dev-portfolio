#!/usr/bin/env python3
"""Generate FILE_TREE.txt for contractor handoff."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORE = {"node_modules", "dist", ".astro", ".git", "__pycache__", "release"}

def walk(path: Path, prefix: str = ""):
    entries = sorted([p for p in path.iterdir() if p.name not in IGNORE], key=lambda p: (not p.is_dir(), p.name.lower()))
    lines = []
    for index, entry in enumerate(entries):
        connector = "└── " if index == len(entries) - 1 else "├── "
        lines.append(prefix + connector + entry.name + ("/" if entry.is_dir() else ""))
        if entry.is_dir():
            extension = "    " if index == len(entries) - 1 else "│   "
            lines.extend(walk(entry, prefix + extension))
    return lines

content = "app-landing-site/\n" + "\n".join(walk(ROOT)) + "\n"
(ROOT / "FILE_TREE.txt").write_text(content, encoding="utf-8")
print("OK: wrote FILE_TREE.txt")
