#!/usr/bin/env python3
"""Audit version consistency, handoff language, status labels, and local Markdown links."""

from __future__ import annotations

import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

from _shared import PROJECT_ROOT

REQUIRED_LOUD_SECTIONS = {
    "CURRENT_STATE.md": ("DONE", "PARTIAL", "NOT FINISHED", "NEXT"),
    "TODO.md": ("DONE", "NOT FINISHED", "NEXT"),
    "CONTINUE_WORK.md": ("DONE", "NOT FINISHED", "NEXT"),
    "WORK_LOG.md": ("DONE", "NOT FINISHED", "NEXT"),
    "PASS_02_STABILIZATION_REPORT.md": ("DONE", "NOT FINISHED", "NEXT"),
    "PASS_03_RELATIONSHIPS_REPORT.md": ("DONE", "PARTIAL", "NOT FINISHED", "NEXT"),
    "PASS_03A_STABILIZATION_REPORT.md": ("DONE", "NOT FINISHED", "NEXT"),
    "PASS_04_ATTACHMENTS_REPORT.md": ("DONE", "PARTIAL", "NOT FINISHED", "NEXT"),
    "PASS_04A_HARDENING_REPORT.md": ("DONE", "PARTIAL", "NOT FINISHED", "NEXT"),
}
STALE_PHRASES = {
    "CONTINUE_WORK.md": ("before beginning a GUI",),
    "WORK_LOG.md": ("Finish import/export atomicity and scale",),
    "documentation/README.md": (
        "promise that GUI, FastAPI, relationships, hooks, or automation execution exists",
    ),
    "README.md": (
        "Relationship fields are IDs without foreign-key enforcement or selectors",
        "backup format v2",
        "multipart requests are buffered in memory",
    ),
    "CURRENT_STATE.md": (
        "Relationship fields validate positive integer IDs but do not enforce targets or foreign keys",
        "Browser multipart requests are buffered in memory",
        "backup format v2",
    ),
    "documentation/13_GUI_AND_THEME_CUSTOMIZATION.md": (
        "multipart request bodies are buffered in memory",
    ),
    "documentation/16_ATTACHMENTS_AND_FILE_STORAGE.md": (
        "Browser request bodies are buffered in memory",
    ),
}
LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
STATUS_PATTERN = re.compile(r"STATUS:\s*([^*\n]+)", re.IGNORECASE)
HARDCODED_RELEASE_ZIP_PATTERN = re.compile(
    r"python-application-starter-kit-\d+\.\d+\.\d+\.zip"
)


def _version_from_package() -> str:
    text = (
        PROJECT_ROOT
        / "src"
        / "python_application_starter_kit"
        / "__init__.py"
    ).read_text(encoding="utf-8")
    match = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    if not match:
        raise ValueError("package __version__ not found")
    return match.group(1)


def _audit_versions(failures: list[str]) -> str:
    project = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = str(project["project"]["version"])
    package_version = _version_from_package()
    if package_version != version:
        failures.append(
            f"version mismatch: pyproject={version}, package={package_version}"
        )

    for name in ("PROJECT_MANIFEST.json", "SCAFFOLD_MANIFEST.json"):
        manifest = json.loads((PROJECT_ROOT / name).read_text(encoding="utf-8"))
        if manifest.get("version") != version:
            failures.append(
                f"version mismatch: pyproject={version}, {name}={manifest.get('version')}"
            )
    generated = (PROJECT_ROOT / "src" / "python_application_starter_kit" / "template_builder" / "generator.py").read_text(encoding="utf-8")
    if f"Python Application Starter Kit {version}" not in generated:
        failures.append("generated-project status does not contain the current version")
    web = (PROJECT_ROOT / "src" / "python_application_starter_kit" / "generic_app_engine" / "web_ui" / "__init__.py").read_text(encoding="utf-8")
    if f"PythonApplicationStarterKit/{version}" not in web:
        failures.append("browser server version does not contain the current version")

    for relative in (
        "README.md",
        "START_HERE.md",
        "CURRENT_STATE.md",
        "RELEASE_CHECKLIST.md",
        "GUMROAD_PRODUCT_BOUNDARY.md",
        "PASS_04A_HARDENING_REPORT.md",
    ):
        document = (PROJECT_ROOT / relative).read_text(encoding="utf-8")
        if version not in document:
            failures.append(f"active truth document does not contain version {version}: {relative}")

    hardening_markers = {
        "src/python_application_starter_kit/generic_app_engine/services/__init__.py":
            "update_with_attachments",
        "src/python_application_starter_kit/generic_app_engine/web_ui/__init__.py":
            "_parse_multipart_stream",
        "src/python_application_starter_kit/generic_app_engine/backup_restore/__init__.py":
            "recover_interrupted_restore",
        "tests/test_pass04a_hardening.py":
            "test_browser_update_is_all_or_nothing_when_later_upload_fails",
    }
    for relative, marker in hardening_markers.items():
        source = (PROJECT_ROOT / relative).read_text(encoding="utf-8")
        if marker not in source:
            failures.append(f"Pass 04A hardening marker missing from {relative}: {marker}")

    return version


def _audit_loud_documents(failures: list[str]) -> None:
    for relative, required in REQUIRED_LOUD_SECTIONS.items():
        path = PROJECT_ROOT / relative
        if not path.is_file():
            failures.append(f"missing required handoff document: {relative}")
            continue
        text = path.read_text(encoding="utf-8")
        for heading in required:
            if heading not in text:
                failures.append(f"{relative} must loudly contain {heading!r}")

    for relative, phrases in STALE_PHRASES.items():
        text = (PROJECT_ROOT / relative).read_text(encoding="utf-8")
        for phrase in phrases:
            if phrase.lower() in text.lower():
                failures.append(f"stale phrase remains in {relative}: {phrase!r}")



def _audit_ci_release_references(failures: list[str]) -> int:
    """Reject version-pinned release ZIP paths that silently rot after version bumps."""

    workflow = PROJECT_ROOT / ".github" / "workflows" / "test.yml"
    if not workflow.is_file():
        failures.append("missing CI workflow: .github/workflows/test.yml")
        return 0
    text = workflow.read_text(encoding="utf-8")
    hardcoded = sorted(set(HARDCODED_RELEASE_ZIP_PATTERN.findall(text)))
    for filename in hardcoded:
        failures.append(
            "CI release-smoke must discover the package output dynamically; "
            f"hardcoded artifact path found: {filename}"
        )
    required_markers = (
        "find dist",
        "python-application-starter-kit-*.zip",
        'checksum="${archive}.sha256"',
        "--run-tests",
        "--run-isolated-install",
    )
    for marker in required_markers:
        if marker not in text:
            failures.append(
                "CI release-smoke is missing required dynamic verification marker: "
                f"{marker!r}"
            )
    return len(hardcoded)

def _audit_markdown_links(failures: list[str]) -> int:
    checked = 0
    for path in PROJECT_ROOT.rglob("*.md"):
        text = path.read_text(encoding="utf-8", errors="replace")
        for raw_target in LINK_PATTERN.findall(text):
            target = raw_target.strip().split("#", 1)[0]
            if not target or "://" in target or target.startswith(("mailto:", "#")):
                continue
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1]
            checked += 1
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(PROJECT_ROOT.resolve())
            except ValueError:
                failures.append(
                    f"Markdown link escapes project root: {path.relative_to(PROJECT_ROOT)} -> {target}"
                )
                continue
            if not resolved.exists():
                failures.append(
                    f"broken Markdown link: {path.relative_to(PROJECT_ROOT)} -> {target}"
                )
    return checked


def _documentation_statuses() -> Counter[str]:
    counts: Counter[str] = Counter()
    for path in (PROJECT_ROOT / "documentation").glob("*.md"):
        text = path.read_text(encoding="utf-8", errors="replace")
        match = STATUS_PATTERN.search("\n".join(text.splitlines()[:8]))
        if not match:
            counts["UNLABELED"] += 1
            continue
        status = match.group(1).strip().upper()
        if "NOT IMPLEMENTED" in status:
            counts["NOT IMPLEMENTED"] += 1
        elif "NOT DECIDED" in status:
            counts["NOT DECIDED"] += 1
        elif "PARTIAL" in status:
            counts["PARTIAL"] += 1
        elif "WORKING" in status:
            counts["WORKING"] += 1
        else:
            counts["OTHER"] += 1
    return counts


def main() -> int:
    failures: list[str] = []
    try:
        version = _audit_versions(failures)
    except (OSError, KeyError, ValueError, json.JSONDecodeError) as exc:
        failures.append(str(exc))
        version = "UNKNOWN"

    _audit_loud_documents(failures)
    hardcoded_ci_archives = _audit_ci_release_references(failures)
    checked_links = _audit_markdown_links(failures)
    status_counts = _documentation_statuses()

    print("=" * 78)
    print("PROJECT TRUTH AUDIT")
    print("=" * 78)
    print(f"Version: {version}")
    print(f"Local Markdown links checked: {checked_links}")
    print(f"Hardcoded CI release archive paths found: {hardcoded_ci_archives}")
    print("Documentation status labels:")
    for status, count in sorted(status_counts.items()):
        print(f"  - {status}: {count}")

    if failures:
        print("\nRESULT: FAIL", file=sys.stderr)
        for failure in failures:
            print(f"[FAIL] {failure}", file=sys.stderr)
        return 1

    print("\nRESULT: PASS")
    print(
        "DONE: versions, loud handoff sections, CI artifact discovery, stale phrases, "
        "and local links agree."
    )
    print("NOT FINISHED: this audit cannot prove unimplemented product features exist.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
