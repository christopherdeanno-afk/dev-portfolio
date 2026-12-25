#!/usr/bin/env python3
"""Verify the docs-heavy scaffold has not been accidentally downgraded."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "SCAFFOLD_MANIFEST.json"

def fail(message: str) -> None:
    print(f"FAIL: {message}")
    sys.exit(1)

def main() -> None:
    if not MANIFEST_PATH.exists():
        fail("SCAFFOLD_MANIFEST.json is missing")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    for rel in manifest.get("requiredTopLevel", []):
        if not (ROOT / rel).exists():
            fail(f"Missing required top-level path: {rel}")

    for doc in manifest.get("requiredDocs", []):
        if not (ROOT / "docs" / doc).exists():
            fail(f"Missing required doc: docs/{doc}")

    for script in manifest.get("requiredScripts", []):
        if not (ROOT / "scripts" / script).exists():
            fail(f"Missing required script: scripts/{script}")

    route_to_file = {
        "/": "index.astro",
        "/privacy": "privacy.astro",
        "/terms": "terms.astro",
        "/support": "support.astro",
        "/contact": "contact.astro",
        "/blog": "blog.astro",
        "/news": "news.astro",
        "/faq": "faq.astro",
        "/status": "status.astro",
        "/account": "account.astro",
        "/dashboard": "dashboard.astro",
        "/admin": "admin.astro",
        "/email-settings": "email-settings.astro",
    }

    for route, filename in route_to_file.items():
        if not (ROOT / "src" / "pages" / filename).exists():
            fail(f"Missing route file for {route}: src/pages/{filename}")

    required_stub_files = [
        "src/lib/emailConnector.stub.ts",
        "src/lib/contactStore.stub.ts",
        "src/lib/adsProvider.stub.ts",
        "src/lib/statusPage.stub.ts",
        "src/lib/accountDashboard.stub.ts",
        "src/lib/domainEmail.stub.ts",
    ]
    for rel in required_stub_files:
        path = ROOT / rel
        if not path.exists():
            fail(f"Missing stub file: {rel}")
        text = path.read_text(encoding="utf-8", errors="ignore")
        if not any(marker in text for marker in ["STUB_ONLY", "NOT_CONFIGURED", "NOT_IMPLEMENTED", "FUTURE FEATURE STUB"]):
            fail(f"Stub file lacks an honest status marker: {rel}")

    print("OK: scaffold integrity verified")

if __name__ == "__main__":
    main()
