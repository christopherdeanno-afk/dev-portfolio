#!/usr/bin/env python3
"""Check that live and future stub routes exist."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "src" / "pages"

EXPECTED = [
    "index.astro",
    "privacy.astro",
    "terms.astro",
    "support.astro",
    "contact.astro",
    "blog.astro",
    "news.astro",
    "faq.astro",
    "status.astro",
    "account.astro",
    "dashboard.astro",
    "admin.astro",
    "email-settings.astro",
]

def main():
    missing = [name for name in EXPECTED if not (PAGES / name).exists()]
    if missing:
        print("ERROR: Missing route files:")
        for name in missing:
            print(f" - src/pages/{name}")
        return 1
    print("OK: all expected live and stub route files exist.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
