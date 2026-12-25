from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.errors import IdentityConflictError
from conversation_foundry.storage import LibraryStorage

PASS02_SCHEMA = """
CREATE TABLE imports (
    import_id TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    format_profile TEXT NOT NULL,
    source_filename TEXT NOT NULL,
    source_size_bytes INTEGER NOT NULL,
    source_sha256 TEXT NOT NULL,
    preserved_relative_path TEXT NOT NULL,
    manifest_relative_path TEXT NOT NULL,
    imported_at_utc TEXT NOT NULL
);
CREATE TABLE conversations (
    canonical_conversation_id TEXT PRIMARY KEY,
    import_id TEXT NOT NULL REFERENCES imports(import_id) ON DELETE RESTRICT,
    provider TEXT NOT NULL,
    source_conversation_id TEXT NOT NULL,
    title TEXT NOT NULL,
    created_at_utc TEXT,
    updated_at_utc TEXT,
    current_node_id TEXT,
    source_record_json TEXT NOT NULL,
    UNIQUE(import_id, source_conversation_id)
);
CREATE TABLE messages (
    canonical_message_id TEXT PRIMARY KEY,
    canonical_conversation_id TEXT NOT NULL REFERENCES conversations(canonical_conversation_id) ON DELETE CASCADE,
    source_message_id TEXT NOT NULL,
    source_node_id TEXT NOT NULL,
    parent_source_node_id TEXT,
    sequence_index INTEGER NOT NULL,
    role TEXT NOT NULL,
    created_at_utc TEXT,
    content_text TEXT NOT NULL,
    source_record_json TEXT NOT NULL,
    UNIQUE(canonical_conversation_id, source_node_id),
    UNIQUE(canonical_conversation_id, sequence_index)
);
"""


def _create_pass02_library(path: Path, raw_records: tuple[str, str]) -> None:
    path.mkdir(parents=True, exist_ok=True)
    db = path / "library.sqlite3"
    connection = sqlite3.connect(db)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(PASS02_SCHEMA)
        for index, raw in enumerate(raw_records, start=1):
            import_id = f"legacy-import-{index}"
            conversation_id = f"legacy-canonical-{index}"
            connection.execute(
                "INSERT INTO imports VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    import_id,
                    "chatgpt",
                    "synthetic_chatgpt_conversations_v1",
                    "conversations.json",
                    100,
                    "same-source-hash",
                    f"source_exports/{import_id}/original_payload/conversations.json",
                    f"source_exports/{import_id}/source_manifest.json",
                    f"2026-08-09T00:0{index}:00Z",
                ),
            )
            connection.execute(
                "INSERT INTO conversations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    conversation_id,
                    import_id,
                    "chatgpt",
                    "stable-source-conversation",
                    "Legacy Conversation",
                    None,
                    None,
                    None,
                    raw,
                ),
            )
            connection.execute(
                "INSERT INTO messages VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    f"legacy-message-{index}",
                    conversation_id,
                    "source-message",
                    "source-node",
                    None,
                    0,
                    "user",
                    None,
                    "same text",
                    '{"message":"same"}',
                ),
            )
        connection.commit()
    finally:
        connection.close()


class Pass02IdentityBackfillTests(unittest.TestCase):
    def test_identical_legacy_duplicates_consolidate_with_observation_history(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            _create_pass02_library(library, ('{"record":"same"}', '{"record":"same"}'))

            storage = LibraryStorage(library)
            storage.initialize()
            summary = storage.library_summary()
            imports = storage.list_imports()
            conversations = storage.list_conversations()

            self.assertEqual(summary.import_count, 2)
            self.assertEqual(summary.unique_conversation_count, 1)
            self.assertEqual(summary.message_count, 1)
            self.assertEqual(summary.conversation_observation_count, 2)
            self.assertEqual(summary.repeated_source_import_count, 1)
            self.assertEqual(len(conversations), 1)
            self.assertEqual(conversations[0].observation_count, 2)
            self.assertIsNone(imports[0].repeated_source_import_id)
            self.assertEqual(imports[1].repeated_source_import_id, imports[0].import_id)
            self.assertEqual(storage.integrity_check(), "ok")

    def test_changed_legacy_duplicates_fail_closed_without_consolidation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            _create_pass02_library(
                library,
                ('{"record":"first"}', '{"record":"changed"}'),
            )
            with self.assertRaises(IdentityConflictError):
                LibraryStorage(library).initialize()

            connection = sqlite3.connect(library / "library.sqlite3")
            try:
                conversation_count = connection.execute(
                    "SELECT COUNT(*) FROM conversations"
                ).fetchone()[0]
                self.assertEqual(conversation_count, 2)
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
