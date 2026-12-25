#!/usr/bin/env python3
"""Validate required keys in src/content/site.yaml.

This script is intentionally small so a contractor can quickly understand it.
It should pass before the project is handed to an IDE or deployed.
"""
from pathlib import Path
import sys

try:
    import yaml
except Exception:
    print("WARN: PyYAML is not installed. Falling back to text-key validation.")
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "src" / "content" / "site.yaml"

REQUIRED_PATHS = [
    ("site", "name"),
    ("site", "contactEmail"),
    ("hero", "title"),
    ("app", "title"),
    ("ads", "status"),
    ("futurePages", "blog"),
    ("futurePages", "emailSettings"),
]

def text_fallback():
    text = CONFIG.read_text(encoding="utf-8")
    missing = []
    for section, key in REQUIRED_PATHS:
        if f"{section}:" not in text or f"  {key}:" not in text and f"    {key}:" not in text:
            missing.append(f"{section}.{key}")
    return missing

def main():
    if not CONFIG.exists():
        print(f"ERROR: Missing {CONFIG}")
        return 1

    if yaml is None:
        missing = text_fallback()
    else:
        data = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
        missing = []
        for section, key in REQUIRED_PATHS:
            if section not in data or key not in data[section]:
                missing.append(f"{section}.{key}")

    if missing:
        print("ERROR: Missing config keys:")
        for item in missing:
            print(f" - {item}")
        return 1

    print("OK: site.yaml contains required MVP keys.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
