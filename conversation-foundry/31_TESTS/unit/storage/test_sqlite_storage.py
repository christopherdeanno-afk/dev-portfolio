from __future__ import annotations

import tempfile
import unittest
from unittest import mock
from pathlib import Path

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


class SQLiteStorageTests(unittest.TestCase):
    def test_import_can_be_retrieved_in_sequence_order(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            result = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            self.assertEqual(LibraryStorage(library).integrity_check(), "ok")
            stored = LibraryStorage(library).retrieve_conversation(
                result.canonical_conversation_ids[0]
            )
            self.assertEqual(stored.import_id, result.receipt.import_id)
            self.assertEqual(
                [message.sequence_index for message in stored.conversation.messages],
                [0, 1, 2],
            )
            self.assertEqual(
                [message.source_node_id for message in stored.conversation.messages],
                ["node-user-001", "node-assistant-001", "node-assistant-002"],
            )

    def test_mature_library_reads_do_not_rehash_full_source_records(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            with mock.patch(
                "conversation_foundry.storage.source_record_sha256",
                side_effect=AssertionError("mature-library fast path unexpectedly rehashed raw JSON"),
            ):
                summary = LibraryStorage(library).library_summary()
            self.assertEqual(summary.unique_conversation_count, 1)
            self.assertEqual(summary.message_count, 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
