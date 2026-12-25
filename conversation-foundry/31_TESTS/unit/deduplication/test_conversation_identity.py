from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.errors import IdentityConflictError
from conversation_foundry.identity import conversation_identity_id, source_record_sha256
from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.storage import LibraryStorage

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class ConversationIdentityTests(unittest.TestCase):
    def test_identity_is_provider_and_source_id_stable(self) -> None:
        first = conversation_identity_id("chatgpt", "conversation-123")
        second = conversation_identity_id("chatgpt", "conversation-123")
        different_provider = conversation_identity_id("other", "conversation-123")
        different_source = conversation_identity_id("chatgpt", "conversation-456")
        self.assertEqual(first, second)
        self.assertNotEqual(first, different_provider)
        self.assertNotEqual(first, different_source)

    def test_source_record_fingerprint_is_deterministic(self) -> None:
        self.assertEqual(source_record_sha256('{"a":1}'), source_record_sha256('{"a":1}'))
        self.assertNotEqual(source_record_sha256('{"a":1}'), source_record_sha256('{"a":2}'))

    def test_exact_reimport_reuses_library_conversation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            first = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            second = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)

            self.assertEqual(first.new_conversation_count, 1)
            self.assertEqual(first.reused_conversation_count, 0)
            self.assertIsNone(first.repeated_source_import_id)
            self.assertEqual(second.new_conversation_count, 0)
            self.assertEqual(second.reused_conversation_count, 1)
            self.assertEqual(second.repeated_source_import_id, first.receipt.import_id)
            self.assertEqual(first.canonical_conversation_ids, second.canonical_conversation_ids)

            summary = LibraryStorage(library).library_summary()
            self.assertEqual(summary.import_count, 2)
            self.assertEqual(summary.unique_conversation_count, 1)
            self.assertEqual(summary.message_count, 3)
            self.assertEqual(summary.conversation_observation_count, 2)
            self.assertEqual(summary.repeated_source_import_count, 1)

    def test_overlapping_import_reuses_exact_and_adds_new_identity(self) -> None:
        original = json.loads(FIXTURE.read_text(encoding="utf-8"))
        new_conversation = json.loads(json.dumps(original[0]))
        new_conversation["id"] = "fixture-conversation-002"
        new_conversation["title"] = "Second Unique Conversation"

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            overlap = root / "overlap.json"
            overlap.write_text(
                json.dumps([original[0], new_conversation], ensure_ascii=False),
                encoding="utf-8",
            )
            library = root / "library"
            first = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            second = ImportPipeline(library).import_chatgpt_synthetic_v1(overlap)

            self.assertEqual(first.new_conversation_count, 1)
            self.assertEqual(second.conversation_count, 2)
            self.assertEqual(second.new_conversation_count, 1)
            self.assertEqual(second.reused_conversation_count, 1)
            self.assertIsNone(second.repeated_source_import_id)

            catalog = LibraryStorage(library).list_conversations()
            self.assertEqual(len(catalog), 2)
            by_source = {entry.source_conversation_id: entry for entry in catalog}
            self.assertEqual(by_source["fixture-conversation-001"].observation_count, 2)
            self.assertEqual(by_source["fixture-conversation-002"].observation_count, 1)

    def test_changed_record_for_same_identity_rolls_back_import(self) -> None:
        changed = json.loads(FIXTURE.read_text(encoding="utf-8"))
        changed[0]["title"] = "Changed title under same stable source ID"

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            changed_path = root / "changed.json"
            changed_path.write_text(json.dumps(changed), encoding="utf-8")
            library = root / "library"
            first = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)

            with self.assertRaises(IdentityConflictError):
                ImportPipeline(library).import_chatgpt_synthetic_v1(changed_path)

            summary = LibraryStorage(library).library_summary()
            self.assertEqual(summary.import_count, 1)
            self.assertEqual(summary.unique_conversation_count, 1)
            self.assertEqual(summary.conversation_observation_count, 1)
            self.assertEqual(
                LibraryStorage(library).list_conversations()[0].canonical_conversation_id,
                first.canonical_conversation_ids[0],
            )

    def test_duplicate_identity_inside_same_import_fails_closed(self) -> None:
        original = json.loads(FIXTURE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            duplicate = root / "duplicate.json"
            duplicate.write_text(json.dumps([original[0], original[0]]), encoding="utf-8")
            library = root / "library"
            with self.assertRaises(IdentityConflictError):
                ImportPipeline(library).import_chatgpt_synthetic_v1(duplicate)
            self.assertEqual(LibraryStorage(library).library_summary().import_count, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
