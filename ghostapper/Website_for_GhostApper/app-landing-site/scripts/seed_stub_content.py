#!/usr/bin/env python3
"""Seed safe placeholder content.

This script is conservative. It does not overwrite existing content unless
called with --force. It exists so ChatGPT/contractors have a clear place to add
future content seeding logic.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "src" / "content" / "placeholder_blog_posts.yaml"

DEFAULT = """posts:
  - slug: "welcome"
    title: "Welcome Post Placeholder"
    status: "STUB_ONLY"
    excerpt: "This is a placeholder blog entry. Blog publishing is not enabled in MVP."
"""

def main():
    force = "--force" in sys.argv
    if TARGET.exists() and not force:
        print(f"OK: {TARGET} already exists. Use --force to overwrite.")
        return 0
    TARGET.write_text(DEFAULT, encoding="utf-8")
    print(f"OK: wrote {TARGET}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
