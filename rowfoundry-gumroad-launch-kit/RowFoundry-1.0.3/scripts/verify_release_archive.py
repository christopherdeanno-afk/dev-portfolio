#!/usr/bin/env python3
"""Validate a release ZIP, its checksum, manifest, contents, and extracted runtime."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

FORBIDDEN_PARTS = {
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
}
FORBIDDEN_NAMES = {".env", ".DS_Store", "Thumbs.db"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".sqlite", ".sqlite3", ".db"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _run(command: list[str], cwd: Path) -> None:
    print(f"[RUN] {' '.join(command)}")
    completed = subprocess.run(command, cwd=cwd, check=False, timeout=900)
    if completed.returncode != 0:
        raise RuntimeError(
            f"command failed with exit code {completed.returncode}: {' '.join(command)}"
        )


def _validate_checksum(archive: Path, checksum_path: Path) -> None:
    expected = checksum_path.read_text(encoding="utf-8").split()[0]
    actual = _sha256(archive)
    if expected != actual:
        raise ValueError(f"checksum mismatch: expected {expected}, got {actual}")
    print(f"[PASS] SHA-256 matches: {actual}")


def _validate_member_name(name: str) -> None:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe ZIP member path: {name}")
    if any(part in FORBIDDEN_PARTS or part.endswith(".egg-info") for part in path.parts):
        raise ValueError(f"forbidden release path: {name}")
    if path.name in FORBIDDEN_NAMES:
        raise ValueError(f"forbidden release file: {name}")
    if path.suffix.lower() in FORBIDDEN_SUFFIXES:
        raise ValueError(f"forbidden release artifact: {name}")


def _validate_archive_structure(archive: Path) -> tuple[str, dict[str, object]]:
    with zipfile.ZipFile(archive) as handle:
        names = [info.filename for info in handle.infolist()]
        duplicates = sorted({name for name in names if names.count(name) > 1})
        if duplicates:
            raise ValueError(f"duplicate ZIP member names: {duplicates}")

        for name in names:
            _validate_member_name(name)

        roots = {PurePosixPath(name).parts[0] for name in names if name}
        if len(roots) != 1:
            raise ValueError(
                f"release must contain exactly one root directory, got {sorted(roots)}"
            )
        archive_root = next(iter(roots))
        manifest_name = f"{archive_root}/RELEASE_MANIFEST.json"
        if names.count(manifest_name) != 1:
            raise ValueError("release must contain exactly one root RELEASE_MANIFEST.json")

        manifest = json.loads(handle.read(manifest_name).decode("utf-8"))
        relative_names = sorted(
            name.removeprefix(f"{archive_root}/")
            for name in names
            if name != f"{archive_root}/" and not name.endswith("/")
        )
        declared = sorted(str(item) for item in manifest.get("files", []))
        if declared != relative_names:
            missing = sorted(set(relative_names) - set(declared))
            extra = sorted(set(declared) - set(relative_names))
            raise ValueError(
                f"manifest file list mismatch; missing declarations={missing}, extra={extra}"
            )
        if manifest.get("file_count") != len(relative_names):
            raise ValueError(
                f"manifest file_count={manifest.get('file_count')} but ZIP contains "
                f"{len(relative_names)} files"
            )

    print("[PASS] No duplicate, unsafe, runtime, cache, database, or secret artifacts")
    print(f"[PASS] Manifest exactly describes all {len(relative_names)} release files")
    return archive_root, manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--checksum", type=Path)
    parser.add_argument(
        "--run-tests",
        action="store_true",
        help="Extract and run compilation, tests, truth audit, and installation verification.",
    )
    parser.add_argument(
        "--run-isolated-install",
        action="store_true",
        help="Build a wheel from the extracted release and install it into a clean virtual environment.",
    )
    args = parser.parse_args()

    archive = args.archive.resolve()
    if not archive.is_file():
        print(f"[FAIL] archive does not exist: {archive}", file=sys.stderr)
        return 2

    try:
        if args.checksum:
            _validate_checksum(archive, args.checksum.resolve())
        archive_root, manifest = _validate_archive_structure(archive)

        if args.run_tests or args.run_isolated_install:
            with tempfile.TemporaryDirectory(prefix="rowfoundry-release-") as temp_name:
                extract_root = Path(temp_name)
                with zipfile.ZipFile(archive) as handle:
                    handle.extractall(extract_root)
                project = extract_root / archive_root

                if args.run_tests:
                    _run(
                        [sys.executable, "-m", "compileall", "-q", "src", "scripts", "tests"],
                        project,
                    )
                    _run([sys.executable, "-m", "pytest", "-vv", "-p", "no:cacheprovider"], project)
                    _run([sys.executable, "scripts/audit_project_truth.py"], project)
                    _run([sys.executable, "scripts/verify_installation.py"], project)

                if args.run_isolated_install:
                    _run(
                        [
                            sys.executable,
                            "scripts/verify_isolated_install.py",
                            "--source",
                            str(project),
                        ],
                        project,
                    )
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print("=" * 78, file=sys.stderr)
        print("RELEASE ARCHIVE VERIFICATION FAILED", file=sys.stderr)
        print("=" * 78, file=sys.stderr)
        print(str(exc), file=sys.stderr)
        return 1

    print("=" * 78)
    print("RELEASE ARCHIVE VERIFIED")
    print("=" * 78)
    print(f"Archive: {archive}")
    print(f"Version: {manifest.get('version', 'UNKNOWN')}")
    print("DONE: checksum/structure/manifest checks passed.")
    print("NOT FINISHED: product limitations remain in CURRENT_STATE.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
