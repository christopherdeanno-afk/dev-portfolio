from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.search import SearchIndexManager

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class SQLiteFtsIndexTests(unittest.TestCase):
    def test_rebuild_indexes_all_canonical_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            result = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            manager = SearchIndexManager(library)
            before = manager.status()
            self.assertFalse(before.is_current)
            self.assertEqual(before.canonical_conversation_count, 1)
            self.assertEqual(before.canonical_message_count, 3)

            after = manager.rebuild()
            self.assertTrue(after.is_current)
            self.assertTrue(after.maintenance_triggers_present)
            self.assertEqual(after.indexed_conversation_count, result.conversation_count)
            self.assertEqual(after.indexed_message_count, result.message_count)

    def test_new_import_is_indexed_transactionally_after_rebuild(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            manager = SearchIndexManager(library)
            self.assertTrue(manager.rebuild().is_current)

            second_records = json.loads(FIXTURE.read_text(encoding="utf-8"))
            second_records[0]["id"] = "fixture-conversation-index-trigger-002"
            second_records[0]["title"] = "Second Index Trigger Conversation"
            second_source = Path(temporary) / "second.json"
            second_source.write_text(json.dumps(second_records), encoding="utf-8")

            ImportPipeline(library).import_chatgpt_synthetic_v1(second_source)
            current = manager.status()
            self.assertTrue(current.is_current)
            self.assertTrue(current.maintenance_triggers_present)
            self.assertEqual(current.canonical_conversation_count, 2)
            self.assertEqual(current.indexed_conversation_count, 2)
            self.assertEqual(current.canonical_message_count, 6)
            self.assertEqual(current.indexed_message_count, 6)

    def test_empty_library_can_build_current_zero_row_index(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            manager = SearchIndexManager(library)
            self.assertFalse(manager.status().is_current)
            status = manager.rebuild()
            self.assertTrue(status.is_current)
            self.assertEqual(status.canonical_conversation_count, 0)
            self.assertEqual(status.indexed_conversation_count, 0)
            self.assertEqual(status.canonical_message_count, 0)
            self.assertEqual(status.indexed_message_count, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
