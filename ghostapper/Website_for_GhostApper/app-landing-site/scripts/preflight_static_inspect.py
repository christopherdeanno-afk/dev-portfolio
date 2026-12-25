#!/usr/bin/env python3
"""Static preflight checks that do not require npm install.

Purpose:
- Catch obvious broken imports before paying IDE tokens or contractor time.
- Verify page/component/lib references point at files that exist.
- Verify core config keys are present in site.yaml.
- Keep this project reviewable from a source-only zip.

This is not a replacement for `npm run check` or `npm run build`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

IMPORT_RE = re.compile(r"import\s+(?:[^'\"]+\s+from\s+)?['\"]([^'\"]+)['\"]")

REQUIRED_CONFIG_PATHS = [
    "site.name",
    "site.description",
    "site.contactEmail",
    "site.supportEmail",
    "site.siteUrl",
    "hero.title",
    "app.title",
    "about.title",
    "ads.status",
    "links.googlePlay",
    "navigation",
    "futurePages.blog.route",
    "futurePages.emailSettings.route",
]

EXTENSIONS = [".ts", ".astro", ".js", ".mjs", ".json", ".yaml", ".yml"]


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    sys.exit(1)


def resolve_relative_import(source_file: Path, specifier: str) -> Path | None:
    if not specifier.startswith("."):
        return None

    base = (source_file.parent / specifier).resolve()

    if base.exists():
        return base

    for ext in EXTENSIONS:
        candidate = Path(str(base) + ext)
        if candidate.exists():
            return candidate

    if base.is_dir():
        for name in ["index.ts", "index.astro", "index.js"]:
            candidate = base / name
            if candidate.exists():
                return candidate

    return None


def check_imports() -> None:
    files = list(SRC.rglob("*.astro")) + list(SRC.rglob("*.ts"))
    missing: list[str] = []

    for source_file in files:
        text = source_file.read_text(encoding="utf-8", errors="ignore")
        for match in IMPORT_RE.finditer(text):
            specifier = match.group(1)
            if specifier.startswith("."):
                resolved = resolve_relative_import(source_file, specifier)
                if resolved is None:
                    rel = source_file.relative_to(ROOT)
                    missing.append(f"{rel}: missing relative import {specifier}")

    if missing:
        print("\n".join(missing))
        fail(f"{len(missing)} missing relative import(s) found")


def check_yaml_key_paths() -> None:
    try:
        import yaml  # type: ignore
    except Exception:
        # PyYAML is not guaranteed. Do a light text fallback instead.
        text = (ROOT / "src" / "content" / "site.yaml").read_text(encoding="utf-8")
        for raw_key in ["site:", "hero:", "app:", "about:", "ads:", "links:", "navigation:", "futurePages:"]:
            if raw_key not in text:
                fail(f"site.yaml appears to be missing top-level key {raw_key}")
        return

    data = yaml.safe_load((ROOT / "src" / "content" / "site.yaml").read_text(encoding="utf-8"))

    for dotted in REQUIRED_CONFIG_PATHS:
        current = data
        for part in dotted.split("."):
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                fail(f"site.yaml missing required key path: {dotted}")


def check_required_docs_are_not_empty() -> None:
    docs = [
        "RUNPOD_DEPLOYMENT.md",
        "PORKBUN_DNS.md",
        "EMAIL_CONNECTOR_STUB.md",
        "CONTACT_FORM_STUB.md",
        "GOOGLE_PLAY_READINESS.md",
        "ADS_INTEGRATION_STUB.md",
        "CONTRACTOR_HANDOFF.md",
        "SOURCE_ZIP_WORKFLOW.md",
        "BUILD_AND_VERIFY_COMMANDS.md",
    ]
    for doc in docs:
        path = ROOT / "docs" / doc
        if not path.exists():
            fail(f"Missing doc: docs/{doc}")
        if len(path.read_text(encoding="utf-8", errors="ignore").strip()) < 80:
            fail(f"Doc looks too empty to be useful: docs/{doc}")


def main() -> None:
    check_imports()
    check_yaml_key_paths()
    check_required_docs_are_not_empty()
    print("OK: static preflight checks passed")


if __name__ == "__main__":
    main()
