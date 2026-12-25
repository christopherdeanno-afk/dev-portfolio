"""Validated, definition-bound ZIP backups with rollback-safe restore."""

from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import tempfile
import uuid
import zipfile
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from python_application_starter_kit.generic_app_engine.configuration import (
    ApplicationDefinition,
    load_application_definition,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication


class BackupError(RuntimeError):
    pass


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def definition_sha256(definition: ApplicationDefinition) -> str:
    """Return a stable identity for the validated application definition."""

    encoded = json.dumps(
        asdict(definition),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _safe_member(name: str) -> bool:
    path = PurePosixPath(name)
    return not path.is_absolute() and ".." not in path.parts


def _database_attachment_rows(database: Path) -> list[dict[str, Any]]:
    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row
    try:
        exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='_starter_kit_attachments'"
        ).fetchone()
        if not exists:
            return []
        return [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM _starter_kit_attachments ORDER BY _id"
            ).fetchall()
        ]
    finally:
        connection.close()


def _attachment_archive_name(stored_name: str) -> str:
    if Path(stored_name).name != stored_name or not stored_name:
        raise BackupError(f"unsafe stored attachment name in metadata: {stored_name!r}")
    return f"attachments/objects/{stored_name[:2]}/{stored_name}"


def _validate_database(database: Path, definition: ApplicationDefinition) -> None:
    connection = sqlite3.connect(database)
    try:
        result = connection.execute("PRAGMA integrity_check").fetchone()
        foreign_keys = connection.execute("PRAGMA foreign_key_check").fetchall()
        if not result or result[0] != "ok":
            raise BackupError(f"restored database failed integrity check: {result}")
        if foreign_keys:
            raise BackupError(
                f"restored database failed foreign-key check: {foreign_keys[0]}"
            )
        for entity in definition.entities:
            table = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
                (entity.name,),
            ).fetchone()
            if table is None:
                raise BackupError(
                    "restored database does not match the application definition: "
                    f"missing table {entity.name!r}"
                )
            columns = {
                str(row[1])
                for row in connection.execute(
                    f'PRAGMA table_info("{entity.name.replace(chr(34), chr(34) * 2)}")'
                ).fetchall()
            }
            expected = {
                "_id",
                "_created_at",
                "_updated_at",
                *(
                    field.name
                    for field in entity.fields
                    if field.field_type != "computed_field"
                ),
            }
            missing = sorted(expected - columns)
            if missing:
                raise BackupError(
                    "restored database does not match the application definition: "
                    f"{entity.name!r} is missing columns {missing}"
                )
    finally:
        connection.close()


def create_backup(
    application: GenericApplication,
    output: str | Path,
    *,
    attachments_directory: str | Path | None = None,
) -> Path:
    if not application.database.path.is_file():
        raise BackupError(f"database does not exist: {application.database.path}")
    application.attachments.process_cleanup_queue()
    attachment_check = application.attachments.verify()
    if not attachment_check["ok"]:
        raise BackupError(
            "ATTACHMENT_INTEGRITY_FAILED: backup refused because attachment metadata and files disagree: "
            + json.dumps(attachment_check, sort_keys=True)
        )
    target = Path(output).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="python-app-kit-backup-") as temp_name:
        temp = Path(temp_name)
        database_copy = temp / "database.sqlite3"
        source_connection = sqlite3.connect(application.database.path)
        destination_connection = sqlite3.connect(database_copy)
        try:
            source_connection.backup(destination_connection)
        finally:
            destination_connection.close()
            source_connection.close()

        files: list[tuple[Path, str]] = [(database_copy, "database.sqlite3")]
        if application.config_path and application.config_path.is_file():
            files.append((application.config_path, "app_config.json"))

        attachment_root = (
            Path(attachments_directory).expanduser().resolve()
            if attachments_directory
            else application.attachments_directory
        )
        rows = _database_attachment_rows(database_copy)
        attachment_manifest: list[dict[str, Any]] = []
        for row in rows:
            archive_name = _attachment_archive_name(str(row["stored_name"]))
            path = (
                attachment_root
                / "objects"
                / str(row["stored_name"])[:2]
                / str(row["stored_name"])
            )
            if not path.is_file():
                raise BackupError(
                    f"ATTACHMENT_FILE_MISSING: metadata row {row['_id']} expects {path}"
                )
            if path.stat().st_size != row["size"] or _sha256(path) != row["sha256"]:
                raise BackupError(
                    f"ATTACHMENT_FILE_TAMPERED: metadata row {row['_id']} differs from {path}"
                )
            files.append((path, archive_name))
            attachment_manifest.append(
                {
                    "id": row["_id"],
                    "entity": row["entity"],
                    "record_id": row["record_id"],
                    "field_name": row["field_name"],
                    "original_name": row["original_name"],
                    "stored_name": row["stored_name"],
                    "mime_type": row["mime_type"],
                    "size": row["size"],
                    "sha256": row["sha256"],
                    "archive_name": archive_name,
                }
            )

        manifest: dict[str, Any] = {
            "format": "python-application-starter-kit-backup-v3",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "application": application.definition.name,
            "package": application.definition.package,
            "schema_version": application.definition.schema_version,
            "definition_sha256": definition_sha256(application.definition),
            "attachments": attachment_manifest,
            "files": {archive_name: _sha256(path) for path, archive_name in files},
        }
        with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, archive_name in files:
                archive.write(path, archive_name)
            archive.writestr("manifest.json", json.dumps(manifest, indent=2) + "\n")
    return target


def inspect_backup(source: str | Path) -> dict[str, Any]:
    path = Path(source).expanduser().resolve()
    if not path.is_file():
        raise BackupError(f"backup does not exist: {path}")
    try:
        with zipfile.ZipFile(path, "r") as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise BackupError("backup contains duplicate ZIP member names")
            if any(not _safe_member(name) for name in names):
                raise BackupError("backup contains an unsafe path")
            try:
                manifest = json.loads(archive.read("manifest.json"))
            except KeyError as exc:
                raise BackupError("backup has no manifest.json") from exc
            except json.JSONDecodeError as exc:
                raise BackupError("backup manifest is invalid JSON") from exc
            backup_format = manifest.get("format")
            if backup_format not in {
                "python-application-starter-kit-backup-v1",
                "python-application-starter-kit-backup-v2",
                "python-application-starter-kit-backup-v3",
            }:
                raise BackupError("unsupported backup format")
            if backup_format == "python-application-starter-kit-backup-v3":
                identity = manifest.get("definition_sha256")
                if (
                    not isinstance(identity, str)
                    or len(identity) != 64
                    or any(character not in "0123456789abcdef" for character in identity)
                ):
                    raise BackupError(
                        "v3 backup manifest has no valid application-definition identity"
                    )
            file_hashes = manifest.get("files")
            if not isinstance(file_hashes, dict) or "database.sqlite3" not in file_hashes:
                raise BackupError("backup manifest does not describe database.sqlite3")
            expected_names = set(file_hashes) | {"manifest.json"}
            if set(names) != expected_names:
                extra = sorted(set(names) - expected_names)
                missing = sorted(expected_names - set(names))
                raise BackupError(
                    f"backup ZIP membership differs from manifest; missing={missing}, extra={extra}"
                )
            for name, expected in file_hashes.items():
                if name not in names:
                    raise BackupError(f"backup is missing {name}")
                actual = hashlib.sha256(archive.read(name)).hexdigest()
                if actual != expected:
                    raise BackupError(f"checksum mismatch for {name}")

            if backup_format in {
                "python-application-starter-kit-backup-v2",
                "python-application-starter-kit-backup-v3",
            }:
                rows = manifest.get("attachments")
                if not isinstance(rows, list):
                    raise BackupError("backup manifest attachments must be an array")
                with tempfile.TemporaryDirectory(
                    prefix="python-app-kit-inspect-"
                ) as temp_name:
                    database_copy = Path(temp_name) / "database.sqlite3"
                    database_copy.write_bytes(archive.read("database.sqlite3"))
                    db_rows = _database_attachment_rows(database_copy)
                by_id = {int(row["_id"]): row for row in db_rows}
                manifest_ids: set[int] = set()
                for item in rows:
                    if not isinstance(item, dict):
                        raise BackupError("attachment manifest entry must be an object")
                    attachment_id = int(item.get("id", 0))
                    manifest_ids.add(attachment_id)
                    row = by_id.get(attachment_id)
                    if row is None:
                        raise BackupError(
                            "attachment manifest references metadata row missing "
                            f"from database: {attachment_id}"
                        )
                    for key in (
                        "entity",
                        "record_id",
                        "field_name",
                        "original_name",
                        "stored_name",
                        "mime_type",
                        "size",
                        "sha256",
                    ):
                        if item.get(key) != row[key]:
                            raise BackupError(
                                "attachment manifest/database mismatch for row "
                                f"{attachment_id}, field {key}"
                            )
                    archive_name = _attachment_archive_name(str(row["stored_name"]))
                    if item.get("archive_name") != archive_name:
                        raise BackupError(
                            f"attachment archive path mismatch for row {attachment_id}"
                        )
                    data = archive.read(archive_name)
                    if (
                        len(data) != row["size"]
                        or hashlib.sha256(data).hexdigest() != row["sha256"]
                    ):
                        raise BackupError(
                            f"attachment binary differs from metadata for row {attachment_id}"
                        )
                if manifest_ids != set(by_id):
                    raise BackupError(
                        "attachment metadata rows and attachment manifest IDs do not match exactly"
                    )
    except zipfile.BadZipFile as exc:
        raise BackupError("backup is not a valid ZIP file") from exc
    return manifest


def _legacy_definition_sha256(source: Path) -> str | None:
    """Read the packaged config identity from a v1/v2 backup when available."""

    with zipfile.ZipFile(source, "r") as archive:
        if "app_config.json" not in archive.namelist():
            return None
        with tempfile.TemporaryDirectory(prefix="python-app-kit-config-") as temp_name:
            path = Path(temp_name) / "app_config.json"
            path.write_bytes(archive.read("app_config.json"))
            try:
                definition = load_application_definition(path)
            except Exception as exc:
                raise BackupError(
                    f"backup app_config.json cannot be validated: {exc}"
                ) from exc
    return definition_sha256(definition)


def _restore_marker(application: GenericApplication) -> Path:
    return application.database.path.parent / (
        f".{application.definition.package}.restore-state.json"
    )


def _write_marker(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _restore_paths(
    application: GenericApplication,
    attachment_root: Path,
    token: str,
) -> dict[str, Path]:
    database = application.database.path
    return {
        "database": database,
        "database_new": database.with_name(database.name + f".restore-new-{token}"),
        "database_old": database.with_name(database.name + f".restore-old-{token}"),
        "attachments": attachment_root,
        "attachments_new": attachment_root.with_name(
            attachment_root.name + f".restore-new-{token}"
        ),
        "attachments_old": attachment_root.with_name(
            attachment_root.name + f".restore-old-{token}"
        ),
    }


def _remove_path(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)


def recover_interrupted_restore(
    application: GenericApplication,
    *,
    attachments_directory: str | Path | None = None,
) -> bool:
    """Recover a restore interrupted after its durable state marker was written."""

    marker = _restore_marker(application)
    if not marker.is_file():
        return False
    try:
        state = json.loads(marker.read_text(encoding="utf-8"))
        token = str(state["token"])
        phase = str(state.get("phase", "prepared"))
        database_existed = bool(state.get("database_existed"))
        attachments_existed = bool(state.get("attachments_existed"))
    except Exception as exc:
        raise BackupError(
            f"RESTORE_RECOVERY_MARKER_INVALID: inspect {marker}: {exc}"
        ) from exc

    attachment_root = (
        Path(attachments_directory).expanduser().resolve()
        if attachments_directory
        else application.attachments_directory
    )
    paths = _restore_paths(application, attachment_root, token)
    try:
        if phase == "verified":
            _remove_path(paths["database_old"])
            _remove_path(paths["attachments_old"])
            _remove_path(paths["database_new"])
            _remove_path(paths["attachments_new"])
        else:
            if paths["database_old"].exists():
                _remove_path(paths["database"])
                paths["database_old"].replace(paths["database"])
            elif not database_existed:
                _remove_path(paths["database"])
            if paths["attachments_old"].exists():
                _remove_path(paths["attachments"])
                paths["attachments_old"].replace(paths["attachments"])
            elif not attachments_existed:
                _remove_path(paths["attachments"])
            _remove_path(paths["database_new"])
            _remove_path(paths["attachments_new"])
        marker.unlink(missing_ok=True)
    except Exception as exc:
        raise BackupError(
            "RESTORE_RECOVERY_FAILED: original state may require manual recovery; "
            f"marker retained at {marker}: {exc}"
        ) from exc
    return True


def _rollback_restore(
    application: GenericApplication,
    attachment_root: Path,
    state: dict[str, Any],
) -> None:
    paths = _restore_paths(application, attachment_root, str(state["token"]))
    database_existed = bool(state["database_existed"])
    attachments_existed = bool(state["attachments_existed"])

    if paths["database_old"].exists():
        _remove_path(paths["database"])
        paths["database_old"].replace(paths["database"])
    elif not database_existed:
        _remove_path(paths["database"])

    if paths["attachments_old"].exists():
        _remove_path(paths["attachments"])
        paths["attachments_old"].replace(paths["attachments"])
    elif not attachments_existed:
        _remove_path(paths["attachments"])

    _remove_path(paths["database_new"])
    _remove_path(paths["attachments_new"])


def restore_backup(
    application: GenericApplication,
    source: str | Path,
    *,
    attachments_directory: str | Path | None = None,
    allow_definition_mismatch: bool = False,
) -> dict[str, Any]:
    """Restore a fully validated backup or leave the original live state intact."""

    attachment_root = (
        Path(attachments_directory).expanduser().resolve()
        if attachments_directory
        else application.attachments_directory
    )
    recover_interrupted_restore(
        application,
        attachments_directory=attachment_root,
    )

    manifest = inspect_backup(source)
    backup_package = manifest.get("package")
    if backup_package != application.definition.package:
        raise BackupError(
            "backup belongs to a different application package: "
            f"{backup_package!r} != {application.definition.package!r}"
        )

    path = Path(source).expanduser().resolve()
    expected_identity = definition_sha256(application.definition)
    backup_identity = manifest.get("definition_sha256")
    if backup_identity is None:
        backup_identity = _legacy_definition_sha256(path)
    if backup_identity != expected_identity and not allow_definition_mismatch:
        detail = (
            "unavailable in this legacy backup"
            if backup_identity is None
            else str(backup_identity)
        )
        raise BackupError(
            "backup application definition does not match the current application; "
            f"backup={detail}, current={expected_identity}. "
            "Use allow_definition_mismatch only during a reviewed migration."
        )

    with tempfile.TemporaryDirectory(prefix="python-app-kit-restore-") as temp_name:
        temp = Path(temp_name)
        with zipfile.ZipFile(path, "r") as archive:
            archive.extract("database.sqlite3", temp)
            restored_database = temp / "database.sqlite3"
            _validate_database(restored_database, application.definition)

            staged_attachments = temp / "attachments-restored"
            staged_attachments.mkdir(parents=True, exist_ok=True)
            for name in archive.namelist():
                if not name.startswith("attachments/") or name.endswith("/"):
                    continue
                relative = PurePosixPath(name).relative_to("attachments")
                destination = staged_attachments.joinpath(*relative.parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(name, "r") as source_handle, destination.open(
                    "wb"
                ) as target_handle:
                    shutil.copyfileobj(source_handle, target_handle, 1024 * 1024)

        staged_application = GenericApplication(
            application.definition,
            restored_database,
            attachments_directory=staged_attachments,
        )
        staged_integrity = staged_application.attachments.verify()
        if not staged_integrity["ok"]:
            raise BackupError(
                "staged attachment files failed metadata verification before restore: "
                + json.dumps(staged_integrity, sort_keys=True)
            )

        token = uuid.uuid4().hex
        paths = _restore_paths(application, attachment_root, token)
        marker = _restore_marker(application)
        application.database.path.parent.mkdir(parents=True, exist_ok=True)
        attachment_root.parent.mkdir(parents=True, exist_ok=True)
        state: dict[str, Any] = {
            "format": "python-application-starter-kit-restore-state-v1",
            "token": token,
            "phase": "prepared",
            "database_existed": paths["database"].exists(),
            "attachments_existed": paths["attachments"].exists(),
            "started_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        try:
            shutil.copy2(restored_database, paths["database_new"])
            shutil.copytree(staged_attachments, paths["attachments_new"])
            _write_marker(marker, state)
        except Exception as exc:
            _remove_path(paths["database_new"])
            _remove_path(paths["attachments_new"])
            marker.unlink(missing_ok=True)
            raise BackupError(
                f"restore staging failed; live state was not changed: {exc}"
            ) from exc

        try:
            if paths["database"].exists():
                existing = sqlite3.connect(paths["database"])
                try:
                    existing.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                finally:
                    existing.close()
            for sidecar in (
                Path(str(paths["database"]) + "-wal"),
                Path(str(paths["database"]) + "-shm"),
            ):
                sidecar.unlink(missing_ok=True)

            if paths["database"].exists():
                paths["database"].replace(paths["database_old"])
            if paths["attachments"].exists():
                paths["attachments"].replace(paths["attachments_old"])
            state["phase"] = "live_moved"
            _write_marker(marker, state)

            paths["database_new"].replace(paths["database"])
            paths["attachments_new"].replace(paths["attachments"])
            state["phase"] = "new_installed"
            _write_marker(marker, state)

            _validate_database(paths["database"], application.definition)
            integrity = application.attachments.verify()
            if not integrity["ok"]:
                raise BackupError(
                    "restored attachment files failed metadata verification: "
                    + json.dumps(integrity, sort_keys=True)
                )
        except Exception as exc:
            try:
                _rollback_restore(application, attachment_root, state)
                marker.unlink(missing_ok=True)
            except Exception as rollback_exc:
                raise BackupError(
                    "restore failed and automatic rollback also failed; "
                    f"recovery marker retained at {marker}; restore error={exc}; "
                    f"rollback error={rollback_exc}"
                ) from exc
            raise BackupError(
                f"restore failed; original database and attachments were restored: {exc}"
            ) from exc

        # From this point onward the new live state has passed every integrity
        # check. A cleanup failure must never roll it back against only half of
        # the retained old state. The verified marker makes cleanup restartable.
        state["phase"] = "verified"
        _write_marker(marker, state)
        try:
            _remove_path(paths["database_old"])
            _remove_path(paths["attachments_old"])
            marker.unlink(missing_ok=True)
        except Exception:
            # Re-run the idempotent verified-state cleanup once. If it still
            # fails, keep the marker so the next application startup can retry.
            recover_interrupted_restore(
                application,
                attachments_directory=attachment_root,
            )

    return manifest
