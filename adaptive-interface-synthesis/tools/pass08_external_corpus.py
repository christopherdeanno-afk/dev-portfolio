#!/usr/bin/env python3
"""Materialize an unchanged external installed-distribution corpus for PASS 08.

The tool copies only regular files that belong to each selected distribution and
remain inside the selected site-packages root.  It never imports the target
packages and never follows symlinks.  A receipt records every copied file and
its SHA-256 digest so later campaign work can prove source immutability.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as metadata
import json
import os
import shutil
from pathlib import Path
from typing import Any

DEFAULT_SITE = Path("/opt/pyvenv/lib/python3.13/site-packages")
DEFAULT_DISTRIBUTIONS = (
    "chardet",
    "idna",
    "semver",
    "Unidecode",
    "url-normalize",
    "Send2Trash",
    "json5",
    "websockets",
    "CairoSVG",
    "markdown-it-py",
    "mrcfile",
)


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def tree_digest(records: list[dict[str, Any]]) -> str:
    value = hashlib.sha256()
    for record in sorted(records, key=lambda item: item["path"]):
        value.update(record["path"].encode("utf-8"))
        value.update(b"\0")
        value.update(record["sha256"].encode("ascii"))
        value.update(b"\0")
        value.update(str(record["size"]).encode("ascii"))
        value.update(b"\0")
    return value.hexdigest()


def safe_slug(name: str, version: str) -> str:
    text = f"{name}-{version}".lower()
    return "".join(ch if ch.isalnum() else "_" for ch in text).strip("_")


def inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def materialize_distribution(name: str, site: Path, destination: Path) -> dict[str, Any]:
    distribution = metadata.distribution(name)
    canonical_name = distribution.metadata.get("Name") or name
    version = distribution.version
    target = destination / safe_slug(canonical_name, version)
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    payload = target / "payload"
    payload.mkdir()

    copied: list[dict[str, Any]] = []
    skipped: list[dict[str, str]] = []
    for declared in sorted(distribution.files or (), key=lambda item: str(item)):
        relative = Path(str(declared))
        source = Path(distribution.locate_file(declared)).resolve()
        if not inside(source, site):
            skipped.append({"path": relative.as_posix(), "reason": "outside_site_packages"})
            continue
        if source.is_symlink():
            skipped.append({"path": relative.as_posix(), "reason": "symlink"})
            continue
        if not source.is_file():
            skipped.append({"path": relative.as_posix(), "reason": "not_regular_file"})
            continue
        if source.suffix in {".pyc", ".pyo"} or "__pycache__" in source.parts:
            skipped.append({"path": relative.as_posix(), "reason": "python_cache"})
            continue
        rel = source.relative_to(site)
        output = payload / rel
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, output)
        os.chmod(output, 0o444)
        copied.append({
            "path": rel.as_posix(),
            "size": output.stat().st_size,
            "sha256": sha256_file(output),
        })

    entry_points = [
        {"name": item.name, "value": item.value, "group": item.group}
        for item in distribution.entry_points
        if item.group == "console_scripts"
    ]
    license_files = [
        item["path"] for item in copied
        if Path(item["path"]).name.lower().startswith(("license", "copying", "notice"))
    ]
    receipt = {
        "schema_version": 1,
        "pass_id": "PASS_08_EXTERNAL_CORPUS_EXPANSION",
        "source_kind": "unchanged_installed_distribution_layout",
        "distribution": {
            "name": canonical_name,
            "version": version,
            "requires_python": distribution.metadata.get("Requires-Python"),
            "requires_dist": distribution.metadata.get_all("Requires-Dist", []),
        },
        "console_entry_points": entry_points,
        "site_packages_root": str(site),
        "copied_file_count": len(copied),
        "copied_byte_count": sum(item["size"] for item in copied),
        "skipped_file_count": len(skipped),
        "license_files": license_files,
        "tree_sha256": tree_digest(copied),
        "files": copied,
        "skipped": skipped,
        "immutability_contract": "Files were copied byte-for-byte without importing the target; copied payload files are read-only and excluded from Russian Doll propagation.",
    }
    (target / "SOURCE_RECEIPT.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(target / "SOURCE_RECEIPT.json", 0o444)
    return {"path": str(payload), "receipt_path": str(target / "SOURCE_RECEIPT.json"), **receipt}


def build_corpus(site: Path, destination: Path, names: list[str]) -> dict[str, Any]:
    site = site.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    results = [materialize_distribution(name, site, destination) for name in names]
    manifest = {
        "schema_version": 1,
        "pass_id": "PASS_08_EXTERNAL_CORPUS_EXPANSION",
        "site_packages_root": str(site),
        "distribution_count": len(results),
        "distributions": [
            {
                "name": result["distribution"]["name"],
                "version": result["distribution"]["version"],
                "path": result["path"],
                "tree_sha256": result["tree_sha256"],
                "console_entry_points": result["console_entry_points"],
                "copied_file_count": result["copied_file_count"],
                "copied_byte_count": result["copied_byte_count"],
            }
            for result in results
        ],
    }
    (destination / "CORPUS_MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--site-packages", type=Path, default=DEFAULT_SITE)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--distribution", action="append", dest="distributions")
    args = parser.parse_args()
    manifest = build_corpus(
        args.site_packages,
        args.destination.resolve(),
        args.distributions or list(DEFAULT_DISTRIBUTIONS),
    )
    print(json.dumps({
        "status": "PASS",
        "distribution_count": manifest["distribution_count"],
        "manifest": str((args.destination.resolve() / "CORPUS_MANIFEST.json")),
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
