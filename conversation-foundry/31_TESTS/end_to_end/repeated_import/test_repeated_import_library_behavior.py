from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.search import SearchIndexManager, SearchService
from conversation_foundry.storage import LibraryStorage

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class RepeatedImportEndToEndTests(unittest.TestCase):
    def test_repeated_export_is_one_searchable_conversation_with_two_observations(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            first = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            SearchIndexManager(library).rebuild()
            second = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)

            self.assertEqual(second.repeated_source_import_id, first.receipt.import_id)
            self.assertTrue(SearchIndexManager(library).status().is_current)
            self.assertEqual(
                len(SearchService(library).search_messages("survives normalization")),
                1,
            )

            summary = LibraryStorage(library).library_summary()
            imports = LibraryStorage(library).list_imports()
            conversations = LibraryStorage(library).list_conversations()
            self.assertEqual(summary.import_count, 2)
            self.assertEqual(summary.unique_conversation_count, 1)
            self.assertEqual(summary.conversation_observation_count, 2)
            self.assertEqual(imports[0].new_conversation_count, 1)
            self.assertEqual(imports[1].reused_conversation_count, 1)
            self.assertEqual(conversations[0].observation_count, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
