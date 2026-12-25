"""Canonical deterministic customer-package finalization for every current lane."""

from __future__ import annotations

import json
import os
import re
import shutil
import stat
import zipfile
from pathlib import Path
from typing import Any

from .errors import PackagingError
from .util import sha256_file, write_json

FORBIDDEN_SEGMENTS = {
    "00_PROJECT_CONTROL", "01_INTAKE", "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS", "03_ANALYSIS_WORKSPACES",
    "23_EVIDENCE_AND_AUDIT", "28_EXPERIMENTS", "29_DATASETS_AND_CORPORA", "31_RECOVERY_AND_ROLLBACK",
    "32_DEVELOPER_TOOLS", "START_HERE.md", "HANDOFF.md", "PROJECT_TRUTH.md", "russian_doll_config.json",
    "PROPAGATION_MANIFEST.md", "project_gate_latest.json", "coherence_ledger.json",
}



def remove_python_caches(package_root: Path) -> None:
    """Remove verified transient bytecode artifacts before customer auditing."""
    for path in sorted(package_root.rglob("__pycache__"), key=lambda item: len(item.parts), reverse=True):
        if path.is_dir():
            shutil.rmtree(path)
    for path in list(package_root.rglob("*.pyc")) + list(package_root.rglob("*.pyo")):
        if path.is_file():
            path.unlink()

def package_checksums(package_root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(package_root)): sha256_file(path)
        for path in sorted(package_root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts and path.name not in {"checksums.sha256", "release_manifest.json"}
    }


def normalize_modes(package_root: Path) -> None:
    for path in package_root.rglob("*"):
        if path.is_symlink():
            continue
        if path.is_dir():
            path.chmod(0o755)
        elif path == package_root / "START_APPLICATION" or path.name == "run_gui.py":
            path.chmod(0o755)
        else:
            path.chmod(0o644)
    original = package_root / "application" / "original_program"
    if original.exists():
        for path in original.rglob("*"):
            if path.is_file():
                path.chmod(0o444)


def scan_structure(package_root: Path) -> None:
    findings: list[str] = []
    absolute_patterns = [
        re.compile(r"/tmp/"), re.compile(r"/mnt/"), re.compile(r"/home/"),
        re.compile(r"[A-Z]:\\(?:Users|Documents and Settings|Windows|ProgramData|Temp|tmp)\\", re.IGNORECASE),
    ]
    for path in package_root.rglob("*"):
        relative = path.relative_to(package_root)
        if path.is_symlink():
            findings.append(f"symlink:{relative}")
            continue
        if any(part in FORBIDDEN_SEGMENTS for part in relative.parts):
            findings.append(f"forbidden-path:{relative}")
        if "__pycache__" in relative.parts or path.suffix in {".pyc", ".pyo"}:
            findings.append(f"cache:{relative}")
        if path.is_file() and (path.suffix.lower() in {".json", ".md", ".txt", ".py", ".sh", ".cfg", ".toml"} or not path.suffix):
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            lowered = text.lower()
            if "russian_doll" in lowered or "propagation_manifest" in lowered:
                findings.append(f"internal-reference:{relative}")
            for pattern in absolute_patterns:
                if pattern.search(text):
                    findings.append(f"host-path:{relative}:{pattern.pattern}")
    if findings:
        raise PackagingError("Customer package contains forbidden internal artifacts.", details={"findings": findings})


def write_deterministic_zip(package_root: Path, zip_path: Path) -> None:
    entries = sorted(path for path in package_root.rglob("*") if path.is_file())
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in entries:
            relative = Path(package_root.name) / path.relative_to(package_root)
            info = zipfile.ZipInfo(str(relative).replace(os.sep, "/"), date_time=(1980, 1, 1, 0, 0, 0))
            mode = path.stat().st_mode & 0o777
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
    if not zip_path.is_file() or zip_path.stat().st_size == 0:
        raise PackagingError("Reproducible ZIP creation failed.")


def finalize_package(package_root: Path, zip_path: Path, *, writable_roots: tuple[Path, ...] = ()) -> dict[str, Any]:
    remove_python_caches(package_root)
    normalize_modes(package_root)
    for root in writable_roots:
        if root.exists():
            root.chmod(0o755)
            for path in root.rglob("*"):
                if path.is_file():
                    path.chmod(0o644)
    scan_structure(package_root)
    verification = package_root / "verification"
    verification.mkdir(parents=True, exist_ok=True)
    checksums = package_checksums(package_root)
    checksum_path = verification / "checksums.sha256"
    checksum_path.write_text("".join(f"{digest}  {relative}\n" for relative, digest in sorted(checksums.items())), encoding="utf-8")
    manifest_path = verification / "release_manifest.json"
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["file_count_excluding_manifest"] = len(checksums) + 1
        write_json(manifest_path, manifest)
    normalize_modes(package_root)
    for root in writable_roots:
        if root.exists():
            root.chmod(0o755)
    if zip_path.exists():
        zip_path.unlink()
    write_deterministic_zip(package_root, zip_path)
    return {"file_count": len([p for p in package_root.rglob('*') if p.is_file()]), "zip_sha256": sha256_file(zip_path)}
