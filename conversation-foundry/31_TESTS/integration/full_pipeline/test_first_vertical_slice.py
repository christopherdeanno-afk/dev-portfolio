from __future__ import annotations

import json
import stat
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.hashing import sha256_file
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


class FirstVerticalSliceTests(unittest.TestCase):
    def test_source_to_verified_retrieval(self) -> None:
        source_hash_before = sha256_file(FIXTURE)
        source_bytes_before = FIXTURE.read_bytes()

        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "foundry-library"
            pipeline = ImportPipeline(library)
            result = pipeline.import_chatgpt_synthetic_v1(FIXTURE)

            self.assertEqual(result.conversation_count, 1)
            self.assertEqual(result.message_count, 3)
            self.assertTrue(result.database_path.is_file())
            self.assertEqual(result.receipt.source_sha256, source_hash_before)

            preserved = library / result.receipt.preserved_relative_path
            manifest_path = library / result.receipt.manifest_relative_path
            self.assertTrue(preserved.is_file())
            self.assertTrue(manifest_path.is_file())
            self.assertEqual(sha256_file(preserved), source_hash_before)
            self.assertEqual(FIXTURE.read_bytes(), source_bytes_before)
            self.assertEqual(sha256_file(FIXTURE), source_hash_before)
            self.assertFalse(bool(preserved.stat().st_mode & stat.S_IWUSR))

            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["source_sha256"], source_hash_before)
            self.assertEqual(manifest["ingest_route_provider_hint"], "chatgpt")
            self.assertEqual(
                manifest["ingest_route_format_profile_hint"],
                "synthetic_chatgpt_conversations_v1",
            )
            self.assertEqual(result.verified_provider, "chatgpt")
            self.assertEqual(
                result.verified_format_profile, "synthetic_chatgpt_conversations_v1"
            )
            self.assertNotIn(str(FIXTURE.parent), manifest_path.read_text(encoding="utf-8"))

            storage = LibraryStorage(library)
            self.assertEqual(storage.integrity_check(), "ok")
            stored = storage.retrieve_conversation(result.canonical_conversation_ids[0])
            conversation = stored.conversation
            self.assertEqual(conversation.source_conversation_id, "fixture-conversation-001")
            self.assertEqual(conversation.title, "Conversation Foundry First Fixture")
            self.assertEqual(conversation.current_node_id, "node-assistant-002")
            self.assertEqual(len(conversation.messages), 3)
            self.assertEqual(conversation.messages[0].role, "user")
            self.assertEqual(
                conversation.messages[0].content_text,
                "Hello Conversation Foundry.",
            )
            self.assertEqual(
                conversation.messages[2].content_text,
                "Line one.\nLine two survives normalization.",
            )
            raw_conversation = json.loads(conversation.source_record_json)
            self.assertTrue(
                raw_conversation["fixture_unknown_field"]["must_remain_in_raw_record"]
            )
            raw_last_message = json.loads(conversation.messages[2].source_record_json)
            self.assertEqual(
                raw_last_message["message"]["metadata"]["fixture_marker"],
                "assistant-two",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
