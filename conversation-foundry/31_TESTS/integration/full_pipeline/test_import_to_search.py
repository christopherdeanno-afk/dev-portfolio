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


class ImportToSearchIntegrationTests(unittest.TestCase):
    def test_preserved_import_can_be_indexed_and_retrieved_by_message_text(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            imported = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            status = SearchIndexManager(library).rebuild()
            self.assertTrue(status.is_current)

            results = SearchService(library).search_messages("survives normalization")
            self.assertEqual(len(results), 1)
            self.assertEqual(
                results[0].canonical_conversation_id,
                imported.canonical_conversation_ids[0],
            )
            self.assertEqual(results[0].sequence_index, 2)

    def test_second_import_is_searchable_without_full_rebuild(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            SearchIndexManager(library).rebuild()
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)

            status = SearchIndexManager(library).status()
            self.assertTrue(status.is_current)
            results = SearchService(library).search_messages("survives normalization")
            self.assertEqual(len(results), 1)
            self.assertEqual(
                LibraryStorage(library).library_summary().conversation_observation_count,
                2,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
