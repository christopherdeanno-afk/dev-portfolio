"""Verified local backup and fresh-library restore for bounded Conversation Foundry state."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import stat
import tempfile
import uuid
import zipfile
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from .assets import AssetManager, AssetError
from .errors import BackupError, BackupValidationError, RestoreError
from .exporting import CanonicalExporter
from .hashing import sha256_file
from .models import BackupSummary, RestoreSummary
from .organization import LibraryOrganizer
from .search import SearchIndexManager
from .storage import LibraryStorage
from .vault import FoundryVault
from .vault_projection import VaultProjector

BACKUP_FORMAT = "conversation_foundry_recovery_backup"
BACKUP_VERSION = 1
_BACKUP_MANIFEST = "backup_manifest.json"
_DATABASE_MEMBER = "library.sqlite3"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _json_bytes(payload: object) -> bytes:
    return (
        json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        + "\n"
    ).encode("utf-8")


def _safe_archive_name(name: str) -> bool:
    if not name or "\\" in name or "\x00" in name:
        return False
    path = PurePosixPath(name)
    if path.is_absolute() or path.as_posix() != name:
        return False
    if any(part in {"", ".", ".."} for part in path.parts):
        return False
    return True


def _preserved_library_files(library_root: Path) -> list[Path]:
    """Collect source custody and Foundry Vault files without following symlinks."""

    files: list[Path] = []
    for relative_root in ("source_exports", "Foundry_Vault"):
        data_root = library_root / relative_root
        if not data_root.exists():
            continue
        if data_root.is_symlink() or not data_root.is_dir():
            raise BackupError(f"{relative_root} must be a real directory when present")
        for directory, directory_names, file_names in os.walk(data_root, followlinks=False):
            base = Path(directory)
            for dirname in list(directory_names):
                candidate = base / dirname
                if candidate.is_symlink():
                    raise BackupError(f"backup refuses symlinked library directory: {candidate}")
            for filename in file_names:
                candidate = base / filename
                if candidate.is_symlink():
                    raise BackupError(f"backup refuses symlinked library file: {candidate}")
                if not candidate.is_file():
                    raise BackupError(f"backup member is not a regular file: {candidate}")
                files.append(candidate)
    return sorted(files, key=lambda path: path.relative_to(library_root).as_posix())


def _archive_info(name: str, *, readonly: bool) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(filename=name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    mode = 0o100444 if readonly else 0o100644
    info.external_attr = mode << 16
    info.create_system = 3
    return info


def _write_member(archive: zipfile.ZipFile, name: str, payload: bytes, *, readonly: bool) -> None:
    archive.writestr(
        _archive_info(name, readonly=readonly),
        payload,
        compress_type=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    )


def _snapshot_database(storage: LibraryStorage, destination: Path) -> None:
    try:
        with storage.connection() as source:
            with closing(sqlite3.connect(destination)) as target:
                with target:
                    source.backup(target)
                    result = target.execute("PRAGMA integrity_check").fetchone()
                    if result is None or str(result[0]) != "ok":
                        raise BackupError(f"SQLite snapshot integrity check failed: {result}")
    except sqlite3.Error as exc:
        raise BackupError(f"failed to create SQLite backup snapshot: {exc}") from exc


def _validate_manifest(manifest: object) -> dict[str, Any]:
    if not isinstance(manifest, dict):
        raise BackupValidationError("backup manifest must be a JSON object")
    if manifest.get("format") != BACKUP_FORMAT:
        raise BackupValidationError("backup format is not recognized")
    if manifest.get("format_version") != BACKUP_VERSION:
        raise BackupValidationError("backup version is not supported")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        raise BackupValidationError("backup manifest files list is missing or empty")
    seen: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise BackupValidationError("backup manifest file entry must be an object")
        name = entry.get("path")
        if not isinstance(name, str) or not _safe_archive_name(name):
            raise BackupValidationError(f"unsafe backup member path: {name!r}")
        if name == _BACKUP_MANIFEST:
            raise BackupValidationError("backup file list must not include its own manifest")
        if name in seen:
            raise BackupValidationError(f"duplicate backup member in manifest: {name}")
        seen.add(name)
        if not isinstance(entry.get("sha256"), str) or len(entry["sha256"]) != 64:
            raise BackupValidationError(f"invalid SHA-256 metadata for backup member: {name}")
        if isinstance(entry.get("size_bytes"), bool) or not isinstance(entry.get("size_bytes"), int) or entry["size_bytes"] < 0:
            raise BackupValidationError(f"invalid size metadata for backup member: {name}")
        if not isinstance(entry.get("readonly"), bool):
            raise BackupValidationError(f"invalid readonly metadata for backup member: {name}")
    if _DATABASE_MEMBER not in seen:
        raise BackupValidationError("backup does not contain library.sqlite3")
    return manifest


class LibraryBackupManager:
    def __init__(self, library_root: Path):
        self.library_root = Path(library_root)
        self.storage = LibraryStorage(self.library_root)

    def create(self, output_path: Path) -> BackupSummary:
        output_path = Path(output_path)
        if not self.library_root.exists():
            raise BackupError(f"library does not exist: {self.library_root}")
        try:
            library_resolved = self.library_root.resolve()
            output_resolved = output_path.resolve()
            if output_resolved == library_resolved or library_resolved in output_resolved.parents:
                raise BackupError("backup archive must be written outside the library being backed up")
        except OSError as exc:
            raise BackupError(f"failed to resolve backup paths: {exc}") from exc

        LibraryOrganizer(self.library_root).initialize()
        FoundryVault(self.library_root).ensure()
        source_files = _preserved_library_files(self.library_root)
        summary = self.storage.library_summary()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix="conversation_foundry_backup_") as temporary:
            snapshot = Path(temporary) / _DATABASE_MEMBER
            _snapshot_database(self.storage, snapshot)

            source_members: list[tuple[str, Path, bool]] = [(_DATABASE_MEMBER, snapshot, False)]
            for path in source_files:
                relative = path.relative_to(self.library_root).as_posix()
                if not _safe_archive_name(relative):
                    raise BackupError(f"source-export path is not portable/safe for backup: {relative!r}")
                readonly = not bool(path.stat().st_mode & stat.S_IWUSR)
                source_members.append((relative, path, readonly))
            source_members.sort(key=lambda item: item[0])

            files_manifest: list[dict[str, object]] = []
            for name, path, readonly in source_members:
                files_manifest.append(
                    {
                        "path": name,
                        "readonly": readonly,
                        "sha256": sha256_file(path),
                        "size_bytes": path.stat().st_size,
                    }
                )

            manifest = {
                "format": BACKUP_FORMAT,
                "format_version": BACKUP_VERSION,
                "created_at_utc": _utc_now(),
                "library_summary": asdict(summary),
                "canonical_state_sha256": CanonicalExporter(self.library_root).state_sha256(),
                "restore_contract": {
                    "target_must_not_exist": True,
                    "search_index_is_derived_and_rebuilt": True,
                    "preserved_source_files_are_hash_verified": True,
                    "foundry_vault_files_are_hash_verified": True,
                },
                "files": files_manifest,
            }
            manifest_bytes = _json_bytes(manifest)
            temporary_archive = output_path.with_suffix(output_path.suffix + ".tmp")
            try:
                with zipfile.ZipFile(temporary_archive, "w") as archive:
                    _write_member(archive, _BACKUP_MANIFEST, manifest_bytes, readonly=False)
                    for name, path, readonly in source_members:
                        _write_member(archive, name, path.read_bytes(), readonly=readonly)
                os.replace(temporary_archive, output_path)
            except (OSError, zipfile.BadZipFile) as exc:
                try:
                    temporary_archive.unlink(missing_ok=True)
                except OSError:
                    pass
                raise BackupError(f"failed to create backup archive: {exc}") from exc

        verified = verify_backup(output_path)
        return BackupSummary(
            archive_path=str(output_path),
            archive_sha256=verified.archive_sha256,
            file_count=verified.file_count,
            conversation_count=verified.conversation_count,
            message_count=verified.message_count,
            import_count=verified.import_count,
            source_file_count=verified.source_file_count,
        )


def verify_backup(archive_path: Path) -> BackupSummary:
    archive_path = Path(archive_path)
    if not archive_path.is_file():
        raise BackupValidationError(f"backup archive not found: {archive_path}")
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            if len(names) != len(set(names)):
                raise BackupValidationError("backup ZIP contains duplicate member names")
            if any(info.is_dir() for info in infos):
                raise BackupValidationError("backup ZIP must not contain directory entries")
            if _BACKUP_MANIFEST not in names:
                raise BackupValidationError("backup manifest is missing")
            manifest = _validate_manifest(json.loads(archive.read(_BACKUP_MANIFEST).decode("utf-8")))
            expected_names = {_BACKUP_MANIFEST} | {entry["path"] for entry in manifest["files"]}
            if set(names) != expected_names:
                missing = sorted(expected_names - set(names))
                unexpected = sorted(set(names) - expected_names)
                raise BackupValidationError(
                    f"backup ZIP member set mismatch; missing={missing}, unexpected={unexpected}"
                )
            for entry in manifest["files"]:
                payload = archive.read(entry["path"])
                if len(payload) != entry["size_bytes"]:
                    raise BackupValidationError(
                        f"backup member size mismatch: {entry['path']}"
                    )
                if _sha256_bytes(payload) != entry["sha256"]:
                    raise BackupValidationError(
                        f"backup member SHA-256 mismatch: {entry['path']}"
                    )
            database_payload = archive.read(_DATABASE_MEMBER)
    except BackupValidationError:
        raise
    except (OSError, zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BackupValidationError(f"cannot validate backup archive: {exc}") from exc

    with tempfile.TemporaryDirectory(prefix="conversation_foundry_verify_backup_") as temporary:
        database_path = Path(temporary) / _DATABASE_MEMBER
        database_path.write_bytes(database_payload)
        try:
            with closing(sqlite3.connect(database_path)) as connection:
                result = connection.execute("PRAGMA integrity_check").fetchone()
        except sqlite3.Error as exc:
            raise BackupValidationError(f"backup SQLite snapshot cannot be opened: {exc}") from exc
        if result is None or str(result[0]) != "ok":
            raise BackupValidationError(f"backup SQLite integrity check failed: {result}")

    canonical_state_sha256 = manifest.get("canonical_state_sha256")
    if not isinstance(canonical_state_sha256, str) or len(canonical_state_sha256) != 64:
        raise BackupValidationError("backup canonical_state_sha256 is missing or invalid")

    library_summary = manifest.get("library_summary")
    if not isinstance(library_summary, dict):
        raise BackupValidationError("backup library_summary is missing")
    required_count_keys = {
        "import_count",
        "unique_conversation_count",
        "message_count",
        "conversation_observation_count",
        "repeated_source_import_count",
        "total_preserved_source_bytes",
        "providers",
    }
    if not required_count_keys.issubset(library_summary):
        raise BackupValidationError("backup library_summary is incomplete")

    files = manifest["files"]
    source_file_count = sum(1 for entry in files if str(entry["path"]).startswith("source_exports/"))
    return BackupSummary(
        archive_path=str(archive_path),
        archive_sha256=hashlib.sha256(archive_path.read_bytes()).hexdigest(),
        file_count=len(files),
        conversation_count=int(library_summary["unique_conversation_count"]),
        message_count=int(library_summary["message_count"]),
        import_count=int(library_summary["import_count"]),
        source_file_count=source_file_count,
    )


def _verify_restored_source_custody(library_root: Path) -> None:
    storage = LibraryStorage(library_root)
    with storage.connection() as connection:
        rows = connection.execute(
            """
            SELECT import_id, source_size_bytes, source_sha256,
                   preserved_relative_path, manifest_relative_path
            FROM imports ORDER BY import_id
            """
        ).fetchall()
    root_resolved = library_root.resolve()
    for row in rows:
        preserved = library_root / str(row["preserved_relative_path"])
        manifest = library_root / str(row["manifest_relative_path"])
        for path, label in ((preserved, "preserved payload"), (manifest, "source manifest")):
            try:
                resolved = path.resolve(strict=True)
            except OSError as exc:
                raise RestoreError(f"restored {label} is missing for {row['import_id']}: {exc}") from exc
            if resolved != root_resolved and root_resolved not in resolved.parents:
                raise RestoreError(f"restored {label} escapes library root: {path}")
            if not resolved.is_file():
                raise RestoreError(f"restored {label} is not a regular file: {path}")
        if preserved.stat().st_size != int(row["source_size_bytes"]):
            raise RestoreError(f"restored source size mismatch for import {row['import_id']}")
        if sha256_file(preserved) != str(row["source_sha256"]):
            raise RestoreError(f"restored source SHA-256 mismatch for import {row['import_id']}")
        try:
            manifest_payload = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RestoreError(f"restored source manifest is unreadable for {row['import_id']}: {exc}") from exc
        if manifest_payload.get("source_sha256") != row["source_sha256"]:
            raise RestoreError(f"restored source manifest hash disagrees for import {row['import_id']}")


def restore_backup(archive_path: Path, target_library_root: Path) -> RestoreSummary:
    archive_path = Path(archive_path)
    target_library_root = Path(target_library_root)
    verified = verify_backup(archive_path)
    if target_library_root.exists():
        raise RestoreError("restore target must not already exist")
    target_library_root.parent.mkdir(parents=True, exist_ok=True)

    staging = Path(
        tempfile.mkdtemp(
            prefix=f".{target_library_root.name}.restore_",
            dir=target_library_root.parent,
        )
    )
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            manifest = _validate_manifest(json.loads(archive.read(_BACKUP_MANIFEST).decode("utf-8")))
            for entry in manifest["files"]:
                name = str(entry["path"])
                destination = staging.joinpath(*PurePosixPath(name).parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                payload = archive.read(name)
                with destination.open("xb") as handle:
                    handle.write(payload)
                    handle.flush()
                    os.fsync(handle.fileno())
                if bool(entry["readonly"]):
                    try:
                        destination.chmod(
                            destination.stat().st_mode
                            & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH)
                        )
                    except OSError:
                        pass

        storage = LibraryStorage(staging)
        if storage.integrity_check() != "ok":
            raise RestoreError("restored SQLite integrity check did not return ok")
        LibraryOrganizer(staging).initialize()
        _verify_restored_source_custody(staging)
        try:
            AssetManager(staging).verify_managed_locations()
        except AssetError as exc:
            raise RestoreError(f"restored managed asset verification failed: {exc}") from exc

        expected_summary = manifest["library_summary"]
        actual_summary = asdict(storage.library_summary())
        normalized_actual = dict(actual_summary)
        normalized_actual["providers"] = list(normalized_actual["providers"])
        normalized_expected = dict(expected_summary)
        normalized_expected["providers"] = list(normalized_expected["providers"])
        if normalized_actual != normalized_expected:
            raise RestoreError(
                "restored library summary does not match backup manifest; "
                f"expected={normalized_expected}, actual={normalized_actual}"
            )

        search_status = SearchIndexManager(staging).rebuild()
        if not search_status.is_current:
            raise RestoreError("restored search index did not rebuild to a current state")
        if storage.integrity_check() != "ok":
            raise RestoreError("restored SQLite integrity failed after search-index rebuild")
        VaultProjector(staging).rebuild_all()
        restored_canonical_state = CanonicalExporter(staging).state_sha256()
        if restored_canonical_state != manifest["canonical_state_sha256"]:
            raise RestoreError("restored canonical logical state does not match backup manifest")

        os.replace(staging, target_library_root)
        return RestoreSummary(
            archive_path=str(archive_path),
            target_library_path=str(target_library_root),
            archive_sha256=verified.archive_sha256,
            conversation_count=verified.conversation_count,
            message_count=verified.message_count,
            import_count=verified.import_count,
            source_file_count=verified.source_file_count,
            search_index_current=True,
        )
    except RestoreError:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    except (OSError, zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError, sqlite3.Error) as exc:
        shutil.rmtree(staging, ignore_errors=True)
        raise RestoreError(f"backup restore failed: {exc}") from exc
