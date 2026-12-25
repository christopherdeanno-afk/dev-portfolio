#!/usr/bin/env python3
"""Create the game-facing Valdoth 0.9.0 content payload from its source ZIP.

This development-time importer archives the delivered workspace ZIP unchanged,
then extracts only the generator-facing JSONL records into the runtime content
payload. It never imports the source workspace's Russian Doll navigation tree
or authoring prose into the player-facing content package.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PAYLOAD_DIRECTORY_NAME = "valdoth_payload"
PACKAGE_VERSION = "valdoth.content.0_9_0"
SOURCE_ROOT = "Rich_Roguelite_Content_Russian_Doll_V1_2"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_relative_path(member_name: str) -> PurePosixPath:
    path = PurePosixPath(member_name)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe archive member: {member_name}")
    if not path.parts or path.parts[0] != SOURCE_ROOT:
        raise ValueError(f"unexpected archive root: {member_name}")
    return PurePosixPath(*path.parts[1:])


def is_selected(relative_path: PurePosixPath) -> bool:
    path = relative_path.as_posix()
    # The authoritative population audit intentionally includes seven retained
    # JSONL examples alongside the compiled library. Preserve those stable
    # records rather than silently dropping them.
    if path.endswith(".jsonl"):
        return True
    return False


def validate_records(payload_root: Path) -> dict[str, object]:
    records = 0
    identifiers: set[str] = set()
    versions: Counter[str] = Counter()
    record_types: Counter[str] = Counter()
    for jsonl_path in sorted(payload_root.rglob("*.jsonl")):
        with jsonl_path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(f"{jsonl_path}:{line_number}: invalid JSON: {error}") from error
                record_id = record.get("id")
                if not isinstance(record_id, str) or not record_id:
                    raise ValueError(f"{jsonl_path}:{line_number}: missing stable id")
                if record_id in identifiers:
                    raise ValueError(f"duplicate stable id after import: {record_id}")
                identifiers.add(record_id)
                version = record.get("content_version")
                record_type = record.get("record_type")
                if not isinstance(version, str) or not isinstance(record_type, str):
                    raise ValueError(f"{jsonl_path}:{line_number}: missing version or record type")
                versions[version] += 1
                record_types[record_type] += 1
                records += 1
    if records != len(identifiers):
        raise ValueError("record and stable-id totals diverged")
    # The package is released as 0.9.0 but deliberately retains the earlier
    # record versions that old generated worlds/saves may still reference.
    # Pass 08 itself must be exactly the declared 10,000-record delta.
    if versions.get(PACKAGE_VERSION, 0) != 10_000:
        raise ValueError(
            f"expected 10,000 Pass 08 records at {PACKAGE_VERSION}; found {dict(versions)}"
        )
    return {
        "jsonl_records": records,
        "unique_stable_ids": len(identifiers),
        "content_versions": dict(sorted(versions.items())),
        "record_types": dict(sorted(record_types.items())),
    }


def inventory(payload_root: Path) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    for path in sorted(item for item in payload_root.rglob("*") if item.is_file()):
        entries.append(
            {
                "path": path.relative_to(payload_root).as_posix(),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
        )
    return entries


def archive_source_zip(source_zip: Path, archive_copy: Path) -> None:
    archive_copy.parent.mkdir(parents=True, exist_ok=True)
    source_hash = sha256_file(source_zip)
    if archive_copy.exists():
        if sha256_file(archive_copy) != source_hash:
            raise ValueError(
                f"archive destination already exists with different contents: {archive_copy}"
            )
        return
    shutil.copy2(source_zip, archive_copy)


def import_payload(source_zip: Path, content_owner: Path, replace: bool) -> dict[str, object]:
    payload_root = content_owner / PAYLOAD_DIRECTORY_NAME
    if payload_root.exists() and not replace:
        raise FileExistsError(f"refusing to overwrite existing payload: {payload_root}")

    with tempfile.TemporaryDirectory(prefix="valdoth-content-import-") as staging_text:
        staging_root = Path(staging_text) / PAYLOAD_DIRECTORY_NAME
        staging_root.mkdir()
        selected_count = 0
        with zipfile.ZipFile(source_zip) as archive:
            if archive.testzip() is not None:
                raise ValueError("archive integrity check failed")
            for member in archive.infolist():
                if member.is_dir():
                    continue
                relative_path = safe_relative_path(member.filename)
                if not is_selected(relative_path):
                    continue
                destination = staging_root / relative_path
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, destination.open("wb") as target:
                    shutil.copyfileobj(source, target)
                selected_count += 1

        record_summary = validate_records(staging_root)
        if record_summary["jsonl_records"] != 137_446:
            raise ValueError(
                "Valdoth Pass 08 record total differs from its declared checkpoint: "
                f"{record_summary['jsonl_records']}"
            )
        file_inventory = inventory(staging_root)
        content_owner.mkdir(parents=True, exist_ok=True)
        if payload_root.exists():
            shutil.rmtree(payload_root)
        shutil.move(str(staging_root), payload_root)

    return {
        "schema_version": 1,
        "package_id": PACKAGE_VERSION,
        "source_archive": {
            "filename": source_zip.name,
            "sha256": sha256_file(source_zip),
            "workspace_root": SOURCE_ROOT,
        },
        "payload_directory": PAYLOAD_DIRECTORY_NAME,
        "selection": {
            "included": [
                "all authoritative JSONL records, including retained examples",
            ],
            "excluded": [
                "source workspace Russian Doll navigation tree",
                "authoring source prose, schemas, tools, evidence, and release scaffolding",
                "raw third-party assets",
            ],
        },
        "files": file_inventory,
        "file_count": selected_count,
        "record_summary": record_summary,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_zip", type=Path, help="Pass 08 content workspace ZIP")
    parser.add_argument(
        "--content-owner",
        type=Path,
        default=PROJECT_ROOT / "content" / "valdoth",
        help="game content owner to create (default: content/valdoth)",
    )
    parser.add_argument(
        "--archive-copy",
        type=Path,
        default=PROJECT_ROOT / "archive" / "historical_evidence" / "Valdoth_Content_Workspace_Pass_08_World_Presentation.zip",
        help="immutable archive copy of the delivered source ZIP",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="replace the exact generated payload directory after successful staging validation",
    )
    args = parser.parse_args()
    source_zip = args.source_zip.resolve()
    content_owner = args.content_owner.resolve()
    archive_copy = args.archive_copy.resolve()
    if not source_zip.is_file():
        parser.error(f"source ZIP does not exist: {source_zip}")
    try:
        manifest = import_payload(source_zip, content_owner, args.replace)
        archive_source_zip(source_zip, archive_copy)
    except (FileExistsError, ValueError, zipfile.BadZipFile) as error:
        print(f"import failed: {error}", file=sys.stderr)
        return 1

    manifest_path = content_owner / "valdoth_package_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"imported_files={manifest['file_count']}")
    print(f"jsonl_records={manifest['record_summary']['jsonl_records']}")
    print(f"source_archive={archive_copy}")
    print(f"manifest={manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
