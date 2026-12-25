"""Fresh-library reconstruction from Conversation Foundry canonical ownership archives."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
import unicodedata
import zipfile
from pathlib import Path
from typing import Any

from .custody import SourceCustody
from .errors import CanonicalImportError, ExportValidationError
from .exporting import CANONICAL_EXPORT_FORMAT, CANONICAL_EXPORT_VERSION, CanonicalExporter, verify_canonical_export
from .identity import conversation_identity_id, source_record_sha256
from .models import CanonicalImportSummary
from .organization import LibraryOrganizer
from .search import SearchIndexManager
from .storage import LibraryStorage
from .vault import FoundryVault
from .vault_projection import VaultProjector

_CANONICAL_PAYLOAD_NAME = "canonical_library.json"
_CANONICAL_IMPORT_PROVIDER = "conversation_foundry"
_CANONICAL_IMPORT_PROFILE = "canonical_export_v1"


def _require_dict(value: object, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise CanonicalImportError(f"{label} must be an object")
    return value


def _require_str(record: dict[str, Any], key: str, label: str, *, allow_empty: bool = False) -> str:
    value = record.get(key)
    if not isinstance(value, str) or (not allow_empty and not value):
        raise CanonicalImportError(f"{label}.{key} must be a non-empty string")
    return value


def _optional_str(record: dict[str, Any], key: str, label: str) -> str | None:
    value = record.get(key)
    if value is not None and not isinstance(value, str):
        raise CanonicalImportError(f"{label}.{key} must be a string or null")
    return value


def _require_nonnegative_int(record: dict[str, Any], key: str, label: str) -> int:
    value = record.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise CanonicalImportError(f"{label}.{key} must be a non-negative integer")
    return value


def _unique_id(records: list[dict[str, Any]], key: str, label: str) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(records):
        value = _require_str(record, key, f"{label}[{index}]")
        if value in result:
            raise CanonicalImportError(f"duplicate {label} {key}: {value}")
        result[value] = record
    return result


def _read_payload(archive_path: Path) -> tuple[dict[str, Any], str, str]:
    """Verify archive/hash/count contract, then return the v1 logical payload."""

    verified = verify_canonical_export(archive_path)
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            payload_bytes = archive.read(_CANONICAL_PAYLOAD_NAME)
        payload = json.loads(payload_bytes.decode("utf-8"))
    except (OSError, zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CanonicalImportError(f"cannot load verified canonical payload: {exc}") from exc
    if not isinstance(payload, dict):
        raise CanonicalImportError("canonical payload root must be an object")
    return payload, verified.archive_sha256, verified.canonical_payload_sha256


def _normalized_name(value: str) -> str:
    return unicodedata.normalize("NFKC", value.strip()).casefold()


def _validate_payload(payload: dict[str, Any]) -> None:
    """Validate relational invariants required to reconstruct a fresh library.

    Archive checksum verification alone is not enough: an internally consistent but
    maliciously/incorrectly rebuilt manifest could bless orphaned rows or broken
    organization relationships.  Import therefore validates the v1 logical graph.
    """

    if payload.get("format") != CANONICAL_EXPORT_FORMAT:
        raise CanonicalImportError("canonical payload format is not recognized")
    if payload.get("format_version") != CANONICAL_EXPORT_VERSION:
        raise CanonicalImportError("canonical payload version is not supported")

    names = (
        "conversations",
        "messages",
        "conversation_identities",
        "tags",
        "conversation_tags",
        "folders",
        "conversation_folder_assignments",
        "favorites",
    )
    lists: dict[str, list[dict[str, Any]]] = {}
    for name in names:
        raw = payload.get(name)
        if not isinstance(raw, list):
            raise CanonicalImportError(f"canonical payload field must be a list: {name}")
        converted: list[dict[str, Any]] = []
        for index, item in enumerate(raw):
            converted.append(_require_dict(item, f"{name}[{index}]"))
        lists[name] = converted

    conversations = _unique_id(lists["conversations"], "canonical_conversation_id", "conversations")
    messages = _unique_id(lists["messages"], "canonical_message_id", "messages")
    identities = _unique_id(lists["conversation_identities"], "identity_id", "conversation_identities")
    tags = _unique_id(lists["tags"], "tag_id", "tags")
    folders = _unique_id(lists["folders"], "folder_id", "folders")

    provider_source_seen: set[tuple[str, str]] = set()
    for conversation_id, record in conversations.items():
        provider = _require_str(record, "provider", f"conversation {conversation_id}")
        source_id = _require_str(record, "source_conversation_id", f"conversation {conversation_id}")
        _require_str(record, "title", f"conversation {conversation_id}", allow_empty=True)
        _optional_str(record, "created_at_utc", f"conversation {conversation_id}")
        _optional_str(record, "updated_at_utc", f"conversation {conversation_id}")
        _optional_str(record, "current_node_id", f"conversation {conversation_id}")
        raw_json = _require_str(record, "source_record_json", f"conversation {conversation_id}", allow_empty=True)
        try:
            json.loads(raw_json)
        except json.JSONDecodeError as exc:
            raise CanonicalImportError(f"conversation {conversation_id} source_record_json is invalid JSON") from exc
        identity_key = (provider, source_id)
        if identity_key in provider_source_seen:
            raise CanonicalImportError(f"duplicate provider/source conversation identity: {provider}:{source_id}")
        provider_source_seen.add(identity_key)

    sequences: set[tuple[str, int]] = set()
    nodes: set[tuple[str, str]] = set()
    for message_id, record in messages.items():
        conversation_id = _require_str(record, "canonical_conversation_id", f"message {message_id}")
        if conversation_id not in conversations:
            raise CanonicalImportError(f"message {message_id} references missing conversation {conversation_id}")
        _require_str(record, "source_message_id", f"message {message_id}")
        node_id = _require_str(record, "source_node_id", f"message {message_id}")
        _optional_str(record, "parent_source_node_id", f"message {message_id}")
        sequence = _require_nonnegative_int(record, "sequence_index", f"message {message_id}")
        _require_str(record, "role", f"message {message_id}")
        _optional_str(record, "created_at_utc", f"message {message_id}")
        _require_str(record, "content_text", f"message {message_id}", allow_empty=True)
        raw_json = _require_str(record, "source_record_json", f"message {message_id}", allow_empty=True)
        try:
            json.loads(raw_json)
        except json.JSONDecodeError as exc:
            raise CanonicalImportError(f"message {message_id} source_record_json is invalid JSON") from exc
        if (conversation_id, sequence) in sequences:
            raise CanonicalImportError(f"duplicate message sequence {sequence} in conversation {conversation_id}")
        if (conversation_id, node_id) in nodes:
            raise CanonicalImportError(f"duplicate source node {node_id} in conversation {conversation_id}")
        sequences.add((conversation_id, sequence))
        nodes.add((conversation_id, node_id))

    identity_by_conversation: dict[str, dict[str, Any]] = {}
    for identity_id, record in identities.items():
        provider = _require_str(record, "provider", f"identity {identity_id}")
        source_id = _require_str(record, "source_conversation_id", f"identity {identity_id}")
        conversation_id = _require_str(record, "canonical_conversation_id", f"identity {identity_id}")
        fingerprint = _require_str(record, "source_record_sha256", f"identity {identity_id}")
        conversation = conversations.get(conversation_id)
        if conversation is None:
            raise CanonicalImportError(f"identity {identity_id} references missing conversation {conversation_id}")
        if conversation_id in identity_by_conversation:
            raise CanonicalImportError(f"conversation {conversation_id} has more than one stable identity")
        if provider != conversation["provider"] or source_id != conversation["source_conversation_id"]:
            raise CanonicalImportError(f"identity {identity_id} disagrees with conversation provider/source identity")
        expected_identity = conversation_identity_id(provider, source_id)
        if identity_id != expected_identity:
            raise CanonicalImportError(f"identity {identity_id} is not the deterministic ID for {provider}:{source_id}")
        expected_fingerprint = source_record_sha256(str(conversation["source_record_json"]))
        if fingerprint != expected_fingerprint:
            raise CanonicalImportError(f"identity {identity_id} source-record fingerprint does not match conversation")
        identity_by_conversation[conversation_id] = record
    if set(identity_by_conversation) != set(conversations):
        missing = sorted(set(conversations) - set(identity_by_conversation))
        raise CanonicalImportError(f"canonical conversations missing stable identities: {missing[:10]}")

    normalized_tags: set[str] = set()
    for tag_id, record in tags.items():
        name = _require_str(record, "name", f"tag {tag_id}")
        normalized = _require_str(record, "normalized_name", f"tag {tag_id}")
        _require_str(record, "created_at_utc", f"tag {tag_id}")
        if normalized != _normalized_name(name):
            raise CanonicalImportError(f"tag {tag_id} normalized_name disagrees with name")
        if normalized in normalized_tags:
            raise CanonicalImportError(f"duplicate normalized tag name: {normalized}")
        normalized_tags.add(normalized)

    sibling_names: set[tuple[str | None, str]] = set()
    parent_map: dict[str, str | None] = {}
    for folder_id, record in folders.items():
        parent = _optional_str(record, "parent_folder_id", f"folder {folder_id}")
        name = _require_str(record, "name", f"folder {folder_id}")
        normalized = _require_str(record, "normalized_name", f"folder {folder_id}")
        _require_str(record, "created_at_utc", f"folder {folder_id}")
        if parent == folder_id:
            raise CanonicalImportError(f"folder {folder_id} cannot parent itself")
        if parent is not None and parent not in folders:
            raise CanonicalImportError(f"folder {folder_id} references missing parent {parent}")
        if normalized != _normalized_name(name):
            raise CanonicalImportError(f"folder {folder_id} normalized_name disagrees with name")
        sibling_key = (parent, normalized)
        if sibling_key in sibling_names:
            raise CanonicalImportError(f"duplicate normalized sibling folder name under {parent}: {normalized}")
        sibling_names.add(sibling_key)
        parent_map[folder_id] = parent
    for folder_id in folders:
        seen: set[str] = set()
        cursor: str | None = folder_id
        while cursor is not None:
            if cursor in seen:
                raise CanonicalImportError(f"folder hierarchy contains a cycle involving {folder_id}")
            seen.add(cursor)
            cursor = parent_map.get(cursor)

    tag_assignments: set[tuple[str, str]] = set()
    for index, record in enumerate(lists["conversation_tags"]):
        label = f"conversation_tags[{index}]"
        conversation_id = _require_str(record, "canonical_conversation_id", label)
        tag_id = _require_str(record, "tag_id", label)
        _require_str(record, "assigned_at_utc", label)
        if conversation_id not in conversations or tag_id not in tags:
            raise CanonicalImportError(f"{label} references a missing conversation or tag")
        key = (conversation_id, tag_id)
        if key in tag_assignments:
            raise CanonicalImportError(f"duplicate conversation/tag assignment: {conversation_id}:{tag_id}")
        tag_assignments.add(key)

    folder_assignments: set[str] = set()
    for index, record in enumerate(lists["conversation_folder_assignments"]):
        label = f"conversation_folder_assignments[{index}]"
        conversation_id = _require_str(record, "canonical_conversation_id", label)
        folder_id = _require_str(record, "folder_id", label)
        _require_str(record, "assigned_at_utc", label)
        if conversation_id not in conversations or folder_id not in folders:
            raise CanonicalImportError(f"{label} references a missing conversation or folder")
        if conversation_id in folder_assignments:
            raise CanonicalImportError(f"conversation {conversation_id} has multiple folder assignments")
        folder_assignments.add(conversation_id)

    favorite_ids: set[str] = set()
    for index, record in enumerate(lists["favorites"]):
        label = f"favorites[{index}]"
        conversation_id = _require_str(record, "canonical_conversation_id", label)
        _require_str(record, "favorited_at_utc", label)
        if conversation_id not in conversations:
            raise CanonicalImportError(f"{label} references missing conversation {conversation_id}")
        if conversation_id in favorite_ids:
            raise CanonicalImportError(f"duplicate favorite conversation: {conversation_id}")
        favorite_ids.add(conversation_id)


def _insert_payload(staging: Path, payload: dict[str, Any], receipt: Any) -> None:
    storage = LibraryStorage(staging)
    organizer = LibraryOrganizer(staging)
    organizer.initialize()
    try:
        with storage.connection() as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO imports (
                        import_id, provider, format_profile, source_filename,
                        source_size_bytes, source_sha256, preserved_relative_path,
                        manifest_relative_path, imported_at_utc, repeated_source_import_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)
                    """,
                    (
                        receipt.import_id,
                        _CANONICAL_IMPORT_PROVIDER,
                        _CANONICAL_IMPORT_PROFILE,
                        receipt.source_filename,
                        receipt.source_size_bytes,
                        receipt.source_sha256,
                        receipt.preserved_relative_path,
                        receipt.manifest_relative_path,
                        receipt.imported_at_utc,
                    ),
                )

                connection.executemany(
                    """
                    INSERT INTO conversations (
                        canonical_conversation_id, import_id, provider,
                        source_conversation_id, title, created_at_utc,
                        updated_at_utc, current_node_id, source_record_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            row["canonical_conversation_id"], receipt.import_id,
                            row["provider"], row["source_conversation_id"], row["title"],
                            row["created_at_utc"], row["updated_at_utc"], row["current_node_id"],
                            row["source_record_json"],
                        )
                        for row in payload["conversations"]
                    ],
                )
                connection.executemany(
                    """
                    INSERT INTO messages (
                        canonical_message_id, canonical_conversation_id,
                        source_message_id, source_node_id, parent_source_node_id,
                        sequence_index, role, created_at_utc, content_text,
                        source_record_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            row["canonical_message_id"], row["canonical_conversation_id"],
                            row["source_message_id"], row["source_node_id"], row["parent_source_node_id"],
                            row["sequence_index"], row["role"], row["created_at_utc"], row["content_text"],
                            row["source_record_json"],
                        )
                        for row in payload["messages"]
                    ],
                )
                connection.executemany(
                    """
                    INSERT INTO conversation_identities (
                        identity_id, provider, source_conversation_id,
                        canonical_conversation_id, source_record_sha256
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            row["identity_id"], row["provider"], row["source_conversation_id"],
                            row["canonical_conversation_id"], row["source_record_sha256"],
                        )
                        for row in payload["conversation_identities"]
                    ],
                )
                connection.executemany(
                    """
                    INSERT INTO import_conversation_observations (
                        import_id, identity_id, observed_source_record_sha256, classification
                    ) VALUES (?, ?, ?, 'new')
                    """,
                    [
                        (receipt.import_id, row["identity_id"], row["source_record_sha256"])
                        for row in payload["conversation_identities"]
                    ],
                )
                connection.executemany(
                    "INSERT INTO tags(tag_id, name, normalized_name, created_at_utc) VALUES (?, ?, ?, ?)",
                    [(r["tag_id"], r["name"], r["normalized_name"], r["created_at_utc"]) for r in payload["tags"]],
                )

                # Parents may appear after children in canonical sort order; insert roots then descendants.
                pending = {row["folder_id"]: row for row in payload["folders"]}
                inserted: set[str] = set()
                while pending:
                    progress = False
                    for folder_id, row in list(pending.items()):
                        parent = row["parent_folder_id"]
                        if parent is None or parent in inserted:
                            connection.execute(
                                """
                                INSERT INTO folders(folder_id, parent_folder_id, name, normalized_name, created_at_utc)
                                VALUES (?, ?, ?, ?, ?)
                                """,
                                (folder_id, parent, row["name"], row["normalized_name"], row["created_at_utc"]),
                            )
                            inserted.add(folder_id)
                            del pending[folder_id]
                            progress = True
                    if not progress:
                        raise CanonicalImportError("folder hierarchy could not be inserted safely")

                connection.executemany(
                    """
                    INSERT INTO conversation_tags(canonical_conversation_id, tag_id, assigned_at_utc)
                    VALUES (?, ?, ?)
                    """,
                    [(r["canonical_conversation_id"], r["tag_id"], r["assigned_at_utc"]) for r in payload["conversation_tags"]],
                )
                connection.executemany(
                    """
                    INSERT INTO conversation_folder_assignments(canonical_conversation_id, folder_id, assigned_at_utc)
                    VALUES (?, ?, ?)
                    """,
                    [(r["canonical_conversation_id"], r["folder_id"], r["assigned_at_utc"]) for r in payload["conversation_folder_assignments"]],
                )
                connection.executemany(
                    """
                    INSERT INTO favorite_conversations(canonical_conversation_id, favorited_at_utc)
                    VALUES (?, ?)
                    """,
                    [(r["canonical_conversation_id"], r["favorited_at_utc"]) for r in payload["favorites"]],
                )
    except CanonicalImportError:
        raise
    except sqlite3.Error as exc:
        raise CanonicalImportError(f"failed to reconstruct canonical library: {exc}") from exc


def import_canonical_archive(archive_path: Path, target_library_root: Path) -> CanonicalImportSummary:
    """Reconstruct logical ownership state into a brand-new library directory."""

    archive_path = Path(archive_path)
    target_library_root = Path(target_library_root)
    if target_library_root.exists():
        raise CanonicalImportError("canonical import target must not already exist")

    try:
        payload, archive_sha256, payload_sha256 = _read_payload(archive_path)
    except ExportValidationError as exc:
        raise CanonicalImportError(f"canonical archive verification failed: {exc}") from exc
    _validate_payload(payload)

    target_library_root.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(
        tempfile.mkdtemp(
            prefix=f".{target_library_root.name}.canonical_import_",
            dir=target_library_root.parent,
        )
    )
    FoundryVault(staging).ensure()
    try:
        receipt = SourceCustody().preserve(
            archive_path,
            staging,
            provider_hint=_CANONICAL_IMPORT_PROVIDER,
            format_profile_hint=_CANONICAL_IMPORT_PROFILE,
        )
        if receipt.source_sha256 != archive_sha256:
            raise CanonicalImportError("preserved canonical archive hash does not match verified archive")
        _insert_payload(staging, payload, receipt)

        storage = LibraryStorage(staging)
        if storage.integrity_check() != "ok":
            raise CanonicalImportError("reconstructed SQLite integrity check did not return ok")
        search_status = SearchIndexManager(staging).rebuild()
        if not search_status.is_current:
            raise CanonicalImportError("reconstructed search index did not become current")
        if storage.integrity_check() != "ok":
            raise CanonicalImportError("SQLite integrity failed after search-index rebuild")
        VaultProjector(staging).rebuild_all()

        reconstructed_sha256 = CanonicalExporter(staging).state_sha256()
        if reconstructed_sha256 != payload_sha256:
            raise CanonicalImportError(
                "reconstructed canonical logical state does not match source archive payload"
            )

        os.replace(staging, target_library_root)
        return CanonicalImportSummary(
            archive_path=str(archive_path),
            archive_sha256=archive_sha256,
            canonical_payload_sha256=payload_sha256,
            target_library_path=str(target_library_root),
            import_id=receipt.import_id,
            conversation_count=len(payload["conversations"]),
            message_count=len(payload["messages"]),
            tag_count=len(payload["tags"]),
            folder_count=len(payload["folders"]),
            favorite_count=len(payload["favorites"]),
            search_index_current=True,
        )
    except CanonicalImportError:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    except (OSError, sqlite3.Error) as exc:
        shutil.rmtree(staging, ignore_errors=True)
        raise CanonicalImportError(f"canonical import failed: {exc}") from exc
