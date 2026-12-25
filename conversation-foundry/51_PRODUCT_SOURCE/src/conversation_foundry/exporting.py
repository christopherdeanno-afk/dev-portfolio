"""Deterministic canonical ownership export for bounded Conversation Foundry data."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import zipfile
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .errors import ExportError, ExportValidationError
from .models import CanonicalExportSummary
from .organization import LibraryOrganizer
from .storage import LibraryStorage

CANONICAL_EXPORT_FORMAT = "conversation_foundry_canonical_export"
CANONICAL_EXPORT_VERSION = 1
_CANONICAL_PAYLOAD_NAME = "canonical_library.json"
_CANONICAL_MANIFEST_NAME = "manifest.json"
_CANONICAL_MEMBERS = {_CANONICAL_MANIFEST_NAME, _CANONICAL_PAYLOAD_NAME}
_FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def _canonical_json_bytes(payload: object) -> bytes:
    return (
        json.dumps(
            payload,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(filename=name, date_time=_FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    info.create_system = 3
    return info


def _write_deterministic_member(archive: zipfile.ZipFile, name: str, payload: bytes) -> None:
    archive.writestr(_zip_info(name), payload, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def _rows(connection: sqlite3.Connection, sql: str) -> list[dict[str, Any]]:
    return [dict(row) for row in connection.execute(sql).fetchall()]


def _require_exact_members(archive: zipfile.ZipFile, expected: set[str]) -> None:
    infos = archive.infolist()
    names = [info.filename for info in infos]
    if len(names) != len(set(names)):
        raise ExportValidationError("canonical export contains duplicate ZIP member names")
    if set(names) != expected:
        missing = sorted(expected - set(names))
        unexpected = sorted(set(names) - expected)
        raise ExportValidationError(
            f"canonical export member set mismatch; missing={missing}, unexpected={unexpected}"
        )
    if any(info.is_dir() for info in infos):
        raise ExportValidationError("canonical export must not contain directory entries")


class CanonicalExporter:
    """Export current canonical library state without provider source-custody payloads.

    The archive intentionally contains canonical conversations/messages, stable
    identity records, and the currently implemented organization state. It does
    not contain preserved source exports, import observations, FTS indexes,
    diagnostics, Russian Doll material, or private development evidence.
    """

    def __init__(self, library_root: Path):
        self.library_root = Path(library_root)
        self.storage = LibraryStorage(self.library_root)
        self.organizer = LibraryOrganizer(self.library_root)

    def _payload(self) -> dict[str, object]:
        self.organizer.initialize()
        try:
            with self.storage.connection() as connection:
                conversations = _rows(
                    connection,
                    """
                    SELECT canonical_conversation_id, provider, source_conversation_id,
                           title, created_at_utc, updated_at_utc, current_node_id,
                           source_record_json
                    FROM conversations
                    ORDER BY provider, source_conversation_id, canonical_conversation_id
                    """,
                )
                messages = _rows(
                    connection,
                    """
                    SELECT canonical_message_id, canonical_conversation_id,
                           source_message_id, source_node_id, parent_source_node_id,
                           sequence_index, role, created_at_utc, content_text,
                           source_record_json
                    FROM messages
                    ORDER BY canonical_conversation_id, sequence_index, canonical_message_id
                    """,
                )
                identities = _rows(
                    connection,
                    """
                    SELECT identity_id, provider, source_conversation_id,
                           canonical_conversation_id, source_record_sha256
                    FROM conversation_identities
                    ORDER BY provider, source_conversation_id, identity_id
                    """,
                )
                tags = _rows(
                    connection,
                    """
                    SELECT tag_id, name, normalized_name, created_at_utc
                    FROM tags
                    ORDER BY normalized_name, tag_id
                    """,
                )
                conversation_tags = _rows(
                    connection,
                    """
                    SELECT canonical_conversation_id, tag_id, assigned_at_utc
                    FROM conversation_tags
                    ORDER BY canonical_conversation_id, tag_id
                    """,
                )
                folders = _rows(
                    connection,
                    """
                    SELECT folder_id, parent_folder_id, name, normalized_name,
                           created_at_utc
                    FROM folders
                    ORDER BY COALESCE(parent_folder_id, ''), normalized_name, folder_id
                    """,
                )
                folder_assignments = _rows(
                    connection,
                    """
                    SELECT canonical_conversation_id, folder_id, assigned_at_utc
                    FROM conversation_folder_assignments
                    ORDER BY canonical_conversation_id
                    """,
                )
                favorites = _rows(
                    connection,
                    """
                    SELECT canonical_conversation_id, favorited_at_utc
                    FROM favorite_conversations
                    ORDER BY canonical_conversation_id
                    """,
                )
        except sqlite3.Error as exc:
            raise ExportError(f"failed to read canonical library state: {exc}") from exc

        return {
            "format": CANONICAL_EXPORT_FORMAT,
            "format_version": CANONICAL_EXPORT_VERSION,
            "scope": {
                "includes": [
                    "canonical_conversations",
                    "canonical_messages",
                    "stable_conversation_identities",
                    "tags",
                    "conversation_tag_assignments",
                    "folders",
                    "conversation_folder_assignments",
                    "favorites",
                ],
                "excludes": [
                    "preserved_source_exports",
                    "import_observation_history",
                    "search_indexes",
                    "assets_and_vault_files",
                    "runtime_logs",
                    "private_development_material",
                    "russian_doll_infrastructure",
                ],
            },
            "conversations": conversations,
            "messages": messages,
            "conversation_identities": identities,
            "tags": tags,
            "conversation_tags": conversation_tags,
            "folders": folders,
            "conversation_folder_assignments": folder_assignments,
            "favorites": favorites,
        }

    def state_sha256(self) -> str:
        """Hash the deterministic canonical ownership payload for parity checks."""

        return _sha256_bytes(_canonical_json_bytes(self._payload()))

    def export(self, output_path: Path) -> CanonicalExportSummary:
        output_path = Path(output_path)
        if output_path.exists() and not output_path.is_file():
            raise ExportError(f"export destination is not a regular file: {output_path}")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        payload = self._payload()
        payload_bytes = _canonical_json_bytes(payload)
        payload_sha256 = _sha256_bytes(payload_bytes)
        manifest = {
            "format": CANONICAL_EXPORT_FORMAT,
            "format_version": CANONICAL_EXPORT_VERSION,
            "canonical_payload": _CANONICAL_PAYLOAD_NAME,
            "canonical_payload_sha256": payload_sha256,
            "counts": {
                "conversations": len(payload["conversations"]),
                "messages": len(payload["messages"]),
                "identities": len(payload["conversation_identities"]),
                "tags": len(payload["tags"]),
                "folders": len(payload["folders"]),
                "favorites": len(payload["favorites"]),
            },
        }
        manifest_bytes = _canonical_json_bytes(manifest)

        temporary = output_path.with_suffix(output_path.suffix + ".tmp")
        try:
            with zipfile.ZipFile(temporary, "w") as archive:
                _write_deterministic_member(archive, _CANONICAL_MANIFEST_NAME, manifest_bytes)
                _write_deterministic_member(archive, _CANONICAL_PAYLOAD_NAME, payload_bytes)
            with temporary.open("rb") as handle:
                os.fsync(handle.fileno())
            os.replace(temporary, output_path)
        except (OSError, zipfile.BadZipFile) as exc:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
            raise ExportError(f"failed to create canonical export: {exc}") from exc

        verified = verify_canonical_export(output_path)
        return CanonicalExportSummary(
            archive_path=str(output_path),
            archive_sha256=verified.archive_sha256,
            canonical_payload_sha256=payload_sha256,
            conversation_count=int(manifest["counts"]["conversations"]),
            message_count=int(manifest["counts"]["messages"]),
            tag_count=int(manifest["counts"]["tags"]),
            folder_count=int(manifest["counts"]["folders"]),
            favorite_count=int(manifest["counts"]["favorites"]),
        )


def verify_canonical_export(archive_path: Path) -> CanonicalExportSummary:
    archive_path = Path(archive_path)
    if not archive_path.is_file():
        raise ExportValidationError(f"canonical export not found: {archive_path}")
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            _require_exact_members(archive, _CANONICAL_MEMBERS)
            manifest_bytes = archive.read(_CANONICAL_MANIFEST_NAME)
            payload_bytes = archive.read(_CANONICAL_PAYLOAD_NAME)
    except (OSError, zipfile.BadZipFile, KeyError) as exc:
        raise ExportValidationError(f"cannot read canonical export: {exc}") from exc

    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        payload = json.loads(payload_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExportValidationError(f"canonical export JSON is invalid: {exc}") from exc

    if manifest.get("format") != CANONICAL_EXPORT_FORMAT:
        raise ExportValidationError("canonical export manifest format is not recognized")
    if manifest.get("format_version") != CANONICAL_EXPORT_VERSION:
        raise ExportValidationError("canonical export version is not supported")
    if payload.get("format") != CANONICAL_EXPORT_FORMAT:
        raise ExportValidationError("canonical payload format is not recognized")
    if payload.get("format_version") != CANONICAL_EXPORT_VERSION:
        raise ExportValidationError("canonical payload version is not supported")
    expected_payload_hash = manifest.get("canonical_payload_sha256")
    actual_payload_hash = _sha256_bytes(payload_bytes)
    if expected_payload_hash != actual_payload_hash:
        raise ExportValidationError("canonical payload SHA-256 does not match manifest")

    required_lists = {
        "conversations",
        "messages",
        "conversation_identities",
        "tags",
        "conversation_tags",
        "folders",
        "conversation_folder_assignments",
        "favorites",
    }
    for key in required_lists:
        if not isinstance(payload.get(key), list):
            raise ExportValidationError(f"canonical payload field must be a list: {key}")

    counts = manifest.get("counts")
    if not isinstance(counts, dict):
        raise ExportValidationError("canonical export manifest counts are missing")
    observed_counts = {
        "conversations": len(payload["conversations"]),
        "messages": len(payload["messages"]),
        "identities": len(payload["conversation_identities"]),
        "tags": len(payload["tags"]),
        "folders": len(payload["folders"]),
        "favorites": len(payload["favorites"]),
    }
    if any(counts.get(key) != value for key, value in observed_counts.items()):
        raise ExportValidationError("canonical export manifest counts do not match payload")

    archive_sha256 = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    return CanonicalExportSummary(
        archive_path=str(archive_path),
        archive_sha256=archive_sha256,
        canonical_payload_sha256=actual_payload_hash,
        conversation_count=observed_counts["conversations"],
        message_count=observed_counts["messages"],
        tag_count=observed_counts["tags"],
        folder_count=observed_counts["folders"],
        favorite_count=observed_counts["favorites"],
    )
