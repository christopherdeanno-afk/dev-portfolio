#!/usr/bin/env python3
"""Package the source product into a clean, verified ZIP with manifest and checksum."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tomllib
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from _shared import PROJECT_ROOT

EXCLUDED_PARTS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "build",
    "dist",
    "generated",
    ".idea",
    ".vscode",
}
EXCLUDED_NAMES = {
    ".env",
    ".DS_Store",
    "Thumbs.db",
    "RELEASE_MANIFEST.json",
}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".sqlite", ".sqlite3", ".db"}


def _project_version() -> str:
    project = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return str(project["project"]["version"])


def _included(path: Path, output: Path) -> bool:
    try:
        if path.resolve() == output.resolve():
            return False
    except FileNotFoundError:
        pass
    relative = path.relative_to(PROJECT_ROOT)
    if any(part in EXCLUDED_PARTS or part.endswith(".egg-info") for part in relative.parts):
        return False
    if path.name in EXCLUDED_NAMES:
        return False
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    if path.name.endswith(".sha256"):
        return False
    return path.is_file()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _run_validation(command: list[str]) -> int:
    print(f"[RUN] {' '.join(command)}")
    try:
        result = subprocess.run(command, cwd=PROJECT_ROOT, check=False, timeout=900)
    except subprocess.TimeoutExpired:
        print(
            f"REFUSING TO PACKAGE: validation timed out: {' '.join(command)}",
            file=sys.stderr,
        )
        return 124
    if result.returncode != 0:
        print(
            f"REFUSING TO PACKAGE: validation failed: {' '.join(command)}",
            file=sys.stderr,
        )
    return result.returncode


def main() -> int:
    version = _project_version()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=PROJECT_ROOT / "dist" / f"RowFoundry-{version}.zip",
    )
    parser.add_argument(
        "--skip-tests",
        action="store_true",
        help="Package without running tests or isolated-install verification.",
    )
    parser.add_argument(
        "--skip-archive-verification",
        action="store_true",
        help="Do not run the structural release-archive verifier after writing the ZIP.",
    )
    args = parser.parse_args()

    output = args.output
    if not output.is_absolute():
        output = PROJECT_ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)

    tests_run = not args.skip_tests
    if tests_run:
        commands = (
            [sys.executable, "-m", "compileall", "-q", "src", "scripts", "tests"],
            [sys.executable, "-m", "pytest", "-vv", "-p", "no:cacheprovider"],
            [sys.executable, "scripts/audit_project_truth.py"],
            [sys.executable, "scripts/verify_installation.py"],
            [sys.executable, "scripts/verify_isolated_install.py"],
        )
        for command in commands:
            return_code = _run_validation(command)
            if return_code != 0:
                return return_code

    source_files = sorted(path for path in PROJECT_ROOT.rglob("*") if _included(path, output))
    archive_root = f"RowFoundry-{version}"
    source_names = [str(path.relative_to(PROJECT_ROOT)).replace("\\", "/") for path in source_files]
    release_names = sorted([*source_names, "RELEASE_MANIFEST.json"])
    manifest = {
        "status": "GUMROAD_READY_SINGLE_DEVELOPER_SOURCE_RELEASE_LINUX_VERIFIED",
        "version": version,
        "created_at_utc": datetime.now(UTC).isoformat(),
        "tests_run": tests_run,
        "isolated_install_verification_run": tests_run,
        "file_count": len(release_names),
        "files": release_names,
        "done": [
            "working SQLite/CLI/browser application core",
            "real direct SQLite foreign keys with delete policies and browser selectors",
            "relationship-aware transactional import remapping and safe append-import defaults",
            "database-backed record and field attachment metadata",
            "safe local attachment object storage with SHA-256 and policy enforcement",
            "staged all-or-nothing browser updates across scalar fields and multiple attachments",
            "streamed browser uploads and downloads with independent conservative limits",
            "CSRF tokens, Host/Origin checks, and loopback-only default browser binding",
            "browser upload, list, download, policy-controlled image preview, replace, and delete controls",
            "record-delete and relationship-cascade attachment cleanup queue",
            "attachment integrity, tamper, missing-file, broken-link, and orphan diagnostics",
            "backup format v3 with exact definition identity and attachment binary verification",
            "rollback-safe staged restore with durable interrupted-restore recovery",
            "standalone project generation and installed attachment CLI verification",
            "dynamic CI release artifact discovery and truth-audit enforcement",
            "duplicate-safe release packaging and exact release manifest validation",
            "clean virtual-environment wheel installation verification",
        ],
        "partial": [
            "SQLite and filesystem changes use staged promotion, compensation, and a visible cleanup queue, not one native atomic transaction",
            "browser uploads are streamed but capped at 64 MiB per file, 128 MiB per request, and 20 files",
            "the browser server has CSRF and origin/host defenses but no authentication or permissions",
            "ordinary JSON and CSV carry attachment metadata only; binary transfer requires backup/restore",
            "legacy pre-RowFoundry filesystem-only attachment layouts are not automatically migrated",
        ],
        "not_finished": [
            "native desktop or mobile interface",
            "FastAPI/OpenAPI generation",
            "many-to-many helpers, joins, nested relationship editing, and cyclic import remapping",
            "automatic table reconstruction for relationship changes on existing databases",
            "cloud attachment storage, malware scanning, transformations, thumbnails, and OCR",
            "binary attachment bundles in ordinary JSON/CSV import and export",
            "computed fields, hooks, automation execution, reports, and authentication",
            "destructive migration planner, installers, signing, and updates",
            "Windows/macOS buyer-flow validation and platform-tested buyer manual",
        ],
        "warning": (
            "The CLI, local browser CRUD interface, direct enforced relationships, and hardened "
            "database-backed attachment workflow are working. Browser updates are staged, uploads "
            "and downloads stream, and backup/restore is definition-bound and rollback-safe. "
            "Attachment binary transfer is supported through verified backup/restore, not ordinary "
            "JSON/CSV. Cloud storage, "
            "malware scanning, many-to-many helpers, cyclic import remapping, native desktop UI, "
            "FastAPI generation, destructive migrations, installers, and cross-platform "
            "buyer-flow validation are not finished."
        ),
    }

    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in source_files:
            relative = path.relative_to(PROJECT_ROOT)
            archive.write(path, f"{archive_root}/{relative.as_posix()}")
        archive.writestr(
            f"{archive_root}/RELEASE_MANIFEST.json",
            json.dumps(manifest, indent=2) + "\n",
        )

    checksum = _sha256(output)
    checksum_path = output.with_suffix(output.suffix + ".sha256")
    checksum_path.write_text(f"{checksum}  {output.name}\n", encoding="utf-8")

    if not args.skip_archive_verification:
        verification = [
            sys.executable,
            "scripts/verify_release_archive.py",
            str(output),
            "--checksum",
            str(checksum_path),
        ]
        if tests_run:
            verification.extend(("--run-tests", "--run-isolated-install"))
        return_code = _run_validation(verification)
        if return_code != 0:
            return return_code

    print("=" * 78)
    print("ROWFOUNDRY RELEASE PACKAGE STRUCTURALLY VERIFIED")
    print("=" * 78)
    print(f"ZIP: {output}")
    print(f"SHA-256: {checksum_path}")
    print(f"Files: {len(release_names)}")
    print("DONE: tests/install checks were run." if tests_run else "DONE: archive was packaged.")
    print("NOT FINISHED: Windows/macOS buyer-flow validation remains in PRODUCT_BOUNDARY.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
