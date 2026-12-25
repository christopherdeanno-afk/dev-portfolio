"""Database-backed attachment metadata and safe local binary storage.

The modern :class:`AttachmentManager` is authoritative. ``AttachmentStore`` is
kept as a small compatibility wrapper for projects created before version 0.3.0.
"""

from __future__ import annotations

import hashlib
import mimetypes
import os
import shutil
import sqlite3
import tempfile
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, BinaryIO

from rowfoundry.generic_app_engine.configuration.models import (
    ApplicationDefinition,
    EntityDefinition,
    FieldDefinition,
)
from rowfoundry.generic_app_engine.database import (
    SQLiteDatabase,
    quote_identifier,
)

_IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".webp")
_IMAGE_MIME_TYPES = ("image/png", "image/jpeg", "image/gif", "image/webp")


class AttachmentError(RuntimeError):
    pass


class AttachmentNotFoundError(AttachmentError):
    pass


class AttachmentPolicyError(AttachmentError):
    pass


class AttachmentIntegrityError(AttachmentError):
    pass


@dataclass(slots=True)
class PreparedAttachment:
    """Validated upload staged on disk but not yet visible to the application."""

    original_name: str
    stored_name: str
    mime_type: str
    size: int
    sha256: str
    staged_path: Path
    final_path: Path
    promoted: bool = False


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _safe_original_name(value: str) -> str:
    name = Path(value.replace("\\", "/")).name.strip()
    if (
        not name
        or name in {".", ".."}
        or any(ord(character) < 32 or ord(character) == 127 for character in name)
    ):
        raise AttachmentPolicyError("ATTACHMENT_INVALID_FILENAME: a real filename is required")
    return name[:255]


def _detected_image_mime(header: bytes) -> str | None:
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if header.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if header.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return "image/webp"
    return None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class AttachmentManager:
    """Store attachment binaries outside SQLite and authoritative metadata inside it."""

    def __init__(
        self,
        definition: ApplicationDefinition,
        database: SQLiteDatabase,
        root: str | Path,
    ) -> None:
        self.definition = definition
        self.database = database
        self.root = Path(root).expanduser().resolve()
        self.objects = self.root / "objects"
        self.staging = self.root / ".staging"

    def _entity(self, entity_name: str) -> EntityDefinition:
        try:
            return self.definition.entity(entity_name)
        except KeyError as exc:
            raise AttachmentPolicyError(f"ATTACHMENT_UNKNOWN_ENTITY: {entity_name!r}") from exc

    def _field(self, entity_name: str, field_name: str | None) -> FieldDefinition | None:
        if field_name is None:
            return None
        entity = self._entity(entity_name)
        try:
            field = entity.field(field_name)
        except KeyError as exc:
            raise AttachmentPolicyError(
                f"ATTACHMENT_UNKNOWN_FIELD: {entity_name}.{field_name}"
            ) from exc
        if field.field_type not in {"file", "image"}:
            raise AttachmentPolicyError(
                f"ATTACHMENT_FIELD_TYPE_REQUIRED: {entity_name}.{field_name} is {field.field_type!r}"
            )
        return field

    def _policy(
        self, field: FieldDefinition | None
    ) -> tuple[int, tuple[str, ...], tuple[str, ...]]:
        settings = self.definition.attachments
        if field is None:
            if not settings.enabled:
                raise AttachmentPolicyError("ATTACHMENTS_DISABLED: attachments are disabled")
            if not settings.general_record_attachments:
                raise AttachmentPolicyError(
                    "GENERAL_ATTACHMENTS_DISABLED: use a configured file or image field"
                )
            return (
                settings.max_size_bytes,
                settings.allowed_extensions,
                settings.allowed_mime_types,
            )
        override = field.attachment
        max_size = (
            override.max_size_bytes
            if override and override.max_size_bytes
            else settings.max_size_bytes
        )
        extensions = (
            override.allowed_extensions
            if override and override.allowed_extensions
            else settings.allowed_extensions
        )
        mime_types = (
            override.allowed_mime_types
            if override and override.allowed_mime_types
            else settings.allowed_mime_types
        )
        if field.field_type == "image":
            extensions = extensions or _IMAGE_EXTENSIONS
            mime_types = mime_types or _IMAGE_MIME_TYPES
        return max_size, extensions, mime_types

    def _object_path(self, stored_name: str) -> Path:
        if Path(stored_name).name != stored_name or not stored_name:
            raise AttachmentIntegrityError("ATTACHMENT_UNSAFE_STORED_NAME")
        target = (self.objects / stored_name[:2] / stored_name).resolve()
        try:
            target.relative_to(self.objects.resolve())
        except ValueError as exc:
            raise AttachmentIntegrityError("ATTACHMENT_PATH_ESCAPE") from exc
        return target

    def _record_exists(self, connection: sqlite3.Connection, entity: str, record_id: int) -> None:
        if record_id < 1:
            raise AttachmentPolicyError("ATTACHMENT_INVALID_RECORD_ID")
        row = connection.execute(
            f"SELECT 1 FROM {quote_identifier(entity)} WHERE _id = ?", (record_id,)
        ).fetchone()
        if row is None:
            raise AttachmentPolicyError(
                f"ATTACHMENT_RECORD_NOT_FOUND: {entity} record {record_id} does not exist"
            )

    def prepare_stream(
        self,
        entity: str,
        source: BinaryIO,
        *,
        original_name: str,
        mime_type: str | None = None,
        field_name: str | None = None,
    ) -> PreparedAttachment:
        """Validate and stage one upload without changing live metadata or objects."""

        field = self._field(entity, field_name)
        safe_name = _safe_original_name(original_name)
        extension = Path(safe_name).suffix.lower()
        max_size, allowed_extensions, allowed_mime_types = self._policy(field)
        if allowed_extensions and extension not in allowed_extensions:
            raise AttachmentPolicyError(
                "ATTACHMENT_EXTENSION_REJECTED: "
                f"{extension or '[none]'} is not allowed; expected {', '.join(allowed_extensions)}"
            )

        self.staging.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_name = tempfile.mkstemp(prefix="upload-", dir=self.staging)
        os.close(descriptor)
        temporary = Path(temporary_name)
        digest = hashlib.sha256()
        size = 0
        first = b""
        try:
            with temporary.open("wb") as target:
                while True:
                    chunk = source.read(1024 * 1024)
                    if not chunk:
                        break
                    if not isinstance(chunk, (bytes, bytearray)):
                        raise AttachmentPolicyError("ATTACHMENT_STREAM_MUST_BE_BINARY")
                    if not first:
                        first = bytes(chunk[:32])
                    size += len(chunk)
                    if size > max_size:
                        raise AttachmentPolicyError(
                            f"ATTACHMENT_TOO_LARGE: maximum is {max_size} bytes"
                        )
                    digest.update(chunk)
                    target.write(chunk)
            guessed = (mimetypes.guess_type(safe_name)[0] or "application/octet-stream").lower()
            declared = (mime_type or "").split(";", 1)[0].strip().lower()
            detected_image = _detected_image_mime(first)
            resolved_mime = detected_image or declared or guessed
            if field is not None and field.field_type == "image":
                if detected_image is None:
                    raise AttachmentPolicyError(
                        "ATTACHMENT_IMAGE_SIGNATURE_REJECTED: file is not a supported PNG, JPEG, GIF, or WebP image"
                    )
                resolved_mime = detected_image
            if allowed_mime_types and resolved_mime not in allowed_mime_types:
                raise AttachmentPolicyError(
                    "ATTACHMENT_MIME_REJECTED: "
                    f"{resolved_mime!r} is not allowed; expected {', '.join(allowed_mime_types)}"
                )
            stored_name = f"{uuid.uuid4().hex}{extension[:16]}"
            return PreparedAttachment(
                original_name=safe_name,
                stored_name=stored_name,
                mime_type=resolved_mime,
                size=size,
                sha256=digest.hexdigest(),
                staged_path=temporary,
                final_path=self._object_path(stored_name),
            )
        except Exception:
            temporary.unlink(missing_ok=True)
            raise

    def discard_prepared(self, prepared: PreparedAttachment) -> None:
        """Remove a staged upload or a promoted upload that must be compensated."""

        prepared.staged_path.unlink(missing_ok=True)
        if prepared.promoted:
            prepared.final_path.unlink(missing_ok=True)
            prepared.promoted = False

    def promote_prepared(self, prepared: PreparedAttachment) -> None:
        """Atomically move one validated staged upload into the object store."""

        prepared.final_path.parent.mkdir(parents=True, exist_ok=True)
        os.replace(prepared.staged_path, prepared.final_path)
        prepared.promoted = True

    def add_prepared_in_transaction(
        self,
        connection: sqlite3.Connection,
        entity: str,
        record_id: int,
        prepared: PreparedAttachment,
        *,
        field_name: str | None = None,
    ) -> int:
        self._field(entity, field_name)
        self._record_exists(connection, entity, record_id)
        if field_name is not None:
            existing = connection.execute(
                "SELECT _id FROM _starter_kit_attachments "
                "WHERE entity=? AND record_id=? AND field_name=?",
                (entity, record_id, field_name),
            ).fetchone()
            if existing is not None:
                raise AttachmentPolicyError("ATTACHMENT_FIELD_ALREADY_SET: use replacement instead")
        now = _utc_now()
        cursor = connection.execute(
            """
            INSERT INTO _starter_kit_attachments(
                entity, record_id, field_name, original_name, stored_name,
                mime_type, size, sha256, created_at, updated_at
            ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entity,
                record_id,
                field_name,
                prepared.original_name,
                prepared.stored_name,
                prepared.mime_type,
                prepared.size,
                prepared.sha256,
                now,
                now,
            ),
        )
        if cursor.lastrowid is None:
            raise AttachmentError("SQLite did not return an ID for the created attachment")
        attachment_id = int(cursor.lastrowid)
        if field_name is not None:
            connection.execute(
                f"UPDATE {quote_identifier(entity)} "
                f"SET {quote_identifier(field_name)}=?, _updated_at=? WHERE _id=?",
                (attachment_id, now, record_id),
            )
        return attachment_id

    def replace_prepared_in_transaction(
        self,
        connection: sqlite3.Connection,
        attachment_id: int,
        prepared: PreparedAttachment,
    ) -> str:
        current = connection.execute(
            "SELECT * FROM _starter_kit_attachments WHERE _id=?", (attachment_id,)
        ).fetchone()
        if current is None:
            raise AttachmentNotFoundError(f"ATTACHMENT_NOT_FOUND: {attachment_id}")
        self._field(str(current["entity"]), current["field_name"])
        now = _utc_now()
        connection.execute(
            """
            UPDATE _starter_kit_attachments
            SET original_name=?, stored_name=?, mime_type=?, size=?, sha256=?, updated_at=?
            WHERE _id=?
            """,
            (
                prepared.original_name,
                prepared.stored_name,
                prepared.mime_type,
                prepared.size,
                prepared.sha256,
                now,
                attachment_id,
            ),
        )
        connection.execute(
            "INSERT OR IGNORE INTO _starter_kit_attachment_cleanup_queue(stored_name, queued_at) "
            "VALUES(?, ?)",
            (current["stored_name"], now),
        )
        return str(current["stored_name"])

    def add_stream(
        self,
        entity: str,
        record_id: int,
        source: BinaryIO,
        *,
        original_name: str,
        mime_type: str | None = None,
        field_name: str | None = None,
    ) -> dict[str, Any]:
        prepared = self.prepare_stream(
            entity,
            source,
            original_name=original_name,
            mime_type=mime_type,
            field_name=field_name,
        )
        attachment_id: int | None = None
        try:
            with self.database.transaction() as connection:
                attachment_id = self.add_prepared_in_transaction(
                    connection,
                    entity,
                    record_id,
                    prepared,
                    field_name=field_name,
                )
                self.promote_prepared(prepared)
        except Exception:
            self.discard_prepared(prepared)
            raise
        assert attachment_id is not None
        return self.get(attachment_id)

    def add(
        self,
        entity: str,
        record_id: int,
        source: str | Path,
        *,
        field_name: str | None = None,
        mime_type: str | None = None,
    ) -> dict[str, Any]:
        path = Path(source).expanduser().resolve()
        if not path.is_file():
            raise AttachmentPolicyError(f"ATTACHMENT_SOURCE_NOT_FOUND: {path}")
        with path.open("rb") as handle:
            return self.add_stream(
                entity,
                record_id,
                handle,
                original_name=path.name,
                mime_type=mime_type,
                field_name=field_name,
            )

    def get(self, attachment_id: int) -> dict[str, Any]:
        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT * FROM _starter_kit_attachments WHERE _id=?", (attachment_id,)
            ).fetchone()
        if row is None:
            raise AttachmentNotFoundError(f"ATTACHMENT_NOT_FOUND: {attachment_id}")
        return dict(row)

    def list(self, entity: str, record_id: int) -> list[dict[str, Any]]:
        self._entity(entity)
        with self.database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM _starter_kit_attachments "
                "WHERE entity=? AND record_id=? ORDER BY created_at, _id",
                (entity, record_id),
            ).fetchall()
        return [dict(row) for row in rows]

    def replace_stream(
        self,
        attachment_id: int,
        source: BinaryIO,
        *,
        original_name: str,
        mime_type: str | None = None,
    ) -> dict[str, Any]:
        current = self.get(attachment_id)
        prepared = self.prepare_stream(
            str(current["entity"]),
            source,
            original_name=original_name,
            mime_type=mime_type,
            field_name=current["field_name"],
        )
        try:
            with self.database.transaction() as connection:
                self.replace_prepared_in_transaction(connection, attachment_id, prepared)
                self.promote_prepared(prepared)
        except Exception:
            self.discard_prepared(prepared)
            raise
        self.process_cleanup_queue()
        return self.get(attachment_id)

    def replace(
        self,
        attachment_id: int,
        source: str | Path,
        *,
        mime_type: str | None = None,
    ) -> dict[str, Any]:
        path = Path(source).expanduser().resolve()
        if not path.is_file():
            raise AttachmentPolicyError(f"ATTACHMENT_SOURCE_NOT_FOUND: {path}")
        with path.open("rb") as handle:
            return self.replace_stream(
                attachment_id, handle, original_name=path.name, mime_type=mime_type
            )

    def delete(self, attachment_id: int) -> None:
        current = self.get(attachment_id)
        field = self._field(current["entity"], current["field_name"])
        if field is not None and field.required:
            raise AttachmentPolicyError(
                "ATTACHMENT_REQUIRED_FIELD_DELETE_REJECTED: replace the file or delete the record"
            )
        now = _utc_now()
        with self.database.transaction() as connection:
            if field is not None:
                connection.execute(
                    f"UPDATE {quote_identifier(current['entity'])} "
                    f"SET {quote_identifier(field.name)}=NULL, _updated_at=? WHERE _id=?",
                    (now, current["record_id"]),
                )
            connection.execute("DELETE FROM _starter_kit_attachments WHERE _id=?", (attachment_id,))
            connection.execute(
                "INSERT OR IGNORE INTO _starter_kit_attachment_cleanup_queue(stored_name, queued_at) "
                "VALUES(?, ?)",
                (current["stored_name"], now),
            )
        self.process_cleanup_queue()

    def path_for(self, attachment_id: int, *, verify: bool = True) -> Path:
        metadata = self.get(attachment_id)
        path = self._object_path(metadata["stored_name"])
        if not path.is_file():
            raise AttachmentIntegrityError(
                f"ATTACHMENT_FILE_MISSING: attachment {attachment_id} expects {metadata['stored_name']}"
            )
        if verify:
            size = path.stat().st_size
            digest = _sha256(path)
            if size != metadata["size"] or digest != metadata["sha256"]:
                raise AttachmentIntegrityError(
                    f"ATTACHMENT_FILE_TAMPERED: attachment {attachment_id} size or SHA-256 differs"
                )
        return path

    def process_cleanup_queue(self) -> dict[str, Any]:
        self.objects.mkdir(parents=True, exist_ok=True)
        deleted: list[str] = []
        failed: list[dict[str, str]] = []
        with self.database.connection() as connection:
            rows = connection.execute(
                "SELECT stored_name FROM _starter_kit_attachment_cleanup_queue ORDER BY queued_at"
            ).fetchall()
        for row in rows:
            name = str(row["stored_name"])
            try:
                target = self._object_path(name)
                if not target.is_file():
                    failed.append(
                        {
                            "stored_name": name,
                            "error": "ATTACHMENT_FILE_MISSING: cleanup queue entry has no physical file",
                        }
                    )
                    continue
                target.unlink()
                with self.database.transaction() as connection:
                    connection.execute(
                        "DELETE FROM _starter_kit_attachment_cleanup_queue WHERE stored_name=?",
                        (name,),
                    )
                deleted.append(name)
            except OSError as exc:
                failed.append({"stored_name": name, "error": str(exc)})
        return {"deleted": deleted, "failed": failed}

    def verify(self) -> dict[str, Any]:
        self.objects.mkdir(parents=True, exist_ok=True)
        with self.database.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM _starter_kit_attachments ORDER BY _id"
            ).fetchall()
            queue = [
                str(row["stored_name"])
                for row in connection.execute(
                    "SELECT stored_name FROM _starter_kit_attachment_cleanup_queue ORDER BY queued_at"
                ).fetchall()
            ]
        expected: set[str] = set()
        missing: list[int] = []
        tampered: list[int] = []
        broken_links: list[int] = []
        field_mismatches: list[int] = []
        for row in rows:
            metadata = dict(row)
            attachment_id = int(metadata["_id"])
            expected.add(str(metadata["stored_name"]))
            path = self._object_path(str(metadata["stored_name"]))
            if not path.is_file():
                missing.append(attachment_id)
            elif path.stat().st_size != metadata["size"] or _sha256(path) != metadata["sha256"]:
                tampered.append(attachment_id)
            try:
                entity = self._entity(str(metadata["entity"]))
                with self.database.connection() as connection:
                    record = connection.execute(
                        f"SELECT * FROM {quote_identifier(entity.name)} WHERE _id=?",
                        (metadata["record_id"],),
                    ).fetchone()
                if record is None:
                    broken_links.append(attachment_id)
                elif metadata["field_name"] is not None:
                    field = entity.field(str(metadata["field_name"]))
                    if (
                        field.field_type not in {"file", "image"}
                        or record[field.name] != attachment_id
                    ):
                        field_mismatches.append(attachment_id)
            except (KeyError, AttachmentError):
                broken_links.append(attachment_id)
        actual = {path.name for path in self.objects.rglob("*") if path.is_file()}
        orphan_files = sorted(actual - expected - set(queue))
        result = {
            "metadata_count": len(rows),
            "missing_attachment_ids": missing,
            "tampered_attachment_ids": tampered,
            "broken_link_attachment_ids": sorted(set(broken_links)),
            "field_mismatch_attachment_ids": sorted(set(field_mismatches)),
            "orphan_stored_names": orphan_files,
            "cleanup_queue": queue,
        }
        result["ok"] = not any(
            result[key]
            for key in (
                "missing_attachment_ids",
                "tampered_attachment_ids",
                "broken_link_attachment_ids",
                "field_mismatch_attachment_ids",
                "orphan_stored_names",
                "cleanup_queue",
            )
        )
        return result


class AttachmentStore:
    """Legacy filesystem-only compatibility API.

    New code must use :class:`AttachmentManager`; this class has no database
    metadata and therefore cannot provide record-link integrity.
    """

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).expanduser().resolve()

    def _record_directory(self, entity: str, record_id: int) -> Path:
        if not entity or not entity.replace("_", "").isalnum() or record_id < 1:
            raise AttachmentError("invalid entity or record id")
        return self.root / entity / str(record_id)

    def add(self, entity: str, record_id: int, source: str | Path) -> dict[str, Any]:
        source_path = Path(source).expanduser().resolve()
        if not source_path.is_file():
            raise AttachmentError(f"attachment source does not exist: {source_path}")
        directory = self._record_directory(entity, record_id)
        directory.mkdir(parents=True, exist_ok=True)
        safe_name = _safe_original_name(source_path.name)
        stored_name = f"{uuid.uuid4().hex}_{safe_name}"
        destination = directory / stored_name
        shutil.copy2(source_path, destination)
        return {
            "name": safe_name,
            "stored_name": stored_name,
            "path": str(destination),
            "size": destination.stat().st_size,
            "sha256": _sha256(destination),
        }

    def list(self, entity: str, record_id: int) -> list[dict[str, Any]]:
        directory = self._record_directory(entity, record_id)
        if not directory.is_dir():
            return []
        return [
            {
                "stored_name": path.name,
                "path": str(path),
                "size": path.stat().st_size,
                "sha256": _sha256(path),
            }
            for path in sorted(directory.iterdir())
            if path.is_file()
        ]

    def delete(self, entity: str, record_id: int, stored_name: str) -> None:
        if Path(stored_name).name != stored_name:
            raise AttachmentError("invalid stored attachment name")
        target = self._record_directory(entity, record_id) / stored_name
        try:
            target.unlink()
        except FileNotFoundError as exc:
            raise AttachmentError(f"attachment was not found: {stored_name}") from exc
