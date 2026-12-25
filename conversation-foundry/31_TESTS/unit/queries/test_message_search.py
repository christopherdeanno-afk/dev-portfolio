from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.errors import SearchIndexStaleError, SearchQueryError
from conversation_foundry.organization import LibraryOrganizer
from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.search import SearchIndexManager, SearchService

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class MessageSearchTests(unittest.TestCase):
    def _library(self, temporary: str) -> Path:
        library = Path(temporary) / "library"
        ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
        SearchIndexManager(library).rebuild()
        return library

    def test_message_search_finds_content_case_insensitively(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            service = SearchService(self._library(temporary))
            results = service.search_messages("SURVIVES normalization")
            self.assertEqual(len(results), 1)
            result = results[0]
            self.assertEqual(result.role, "assistant")
            self.assertEqual(result.sequence_index, 2)
            self.assertIn("survives normalization", result.content_text.lower())
            self.assertIn("[", result.snippet)

    def test_role_filter_is_applied_after_full_text_match(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            service = SearchService(self._library(temporary))
            self.assertEqual(len(service.search_messages("first", role="assistant")), 1)
            self.assertEqual(len(service.search_messages("first", role="user")), 0)
            self.assertEqual(len(service.search_messages("first", role="system")), 0)

    def test_title_search_finds_conversation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            service = SearchService(self._library(temporary))
            results = service.search_conversation_titles("Foundry First")
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].source_conversation_id, "fixture-conversation-001")

    def test_fts_operators_are_not_passed_through_as_query_syntax(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            service = SearchService(self._library(temporary))
            # OR and NOT are treated as ordinary word tokens in this bounded API.
            results = service.search_messages("Hello OR Foundry")
            self.assertEqual(len(results), 0)

    def test_blank_or_punctuation_only_query_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            service = SearchService(self._library(temporary))
            with self.assertRaises(SearchQueryError):
                service.search_messages("   --- !!!   ")

    def test_stale_index_is_refused_until_rebuilt(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = self._library(temporary)
            manager = SearchIndexManager(library)
            with manager.storage.connection() as connection:
                with connection:
                    connection.execute("DROP TRIGGER cf_search_messages_insert")
            service = SearchService(library)
            with self.assertRaises(SearchIndexStaleError):
                service.search_messages("Foundry")
            SearchIndexManager(library).rebuild()
            self.assertGreaterEqual(len(service.search_messages("Foundry")), 1)

    def test_organization_filters_narrow_message_and_title_search(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library = root / "library"
            first = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)

            second_records = json.loads(FIXTURE.read_text(encoding="utf-8"))
            second_records[0]["id"] = "fixture-conversation-filter-002"
            second_records[0]["title"] = "Conversation Foundry Filter Twin"
            second_source = root / "second.json"
            second_source.write_text(json.dumps(second_records), encoding="utf-8")
            second = ImportPipeline(library).import_chatgpt_synthetic_v1(second_source)

            SearchIndexManager(library).rebuild()
            organizer = LibraryOrganizer(library)
            tag = organizer.create_tag("Keep")
            folder = organizer.create_folder("Selected")
            selected_id = second.canonical_conversation_ids[0]
            organizer.assign_tag(selected_id, tag.tag_id)
            organizer.assign_folder(selected_id, folder.folder_id)
            organizer.favorite(selected_id)

            service = SearchService(library)
            self.assertEqual(len(service.search_messages("survives normalization")), 2)
            self.assertEqual(
                [r.canonical_conversation_id for r in service.search_messages(
                    "survives normalization", tag_id=tag.tag_id
                )],
                [selected_id],
            )
            self.assertEqual(
                [r.canonical_conversation_id for r in service.search_messages(
                    "survives normalization", folder_id=folder.folder_id
                )],
                [selected_id],
            )
            self.assertEqual(
                [r.canonical_conversation_id for r in service.search_messages(
                    "survives normalization", favorites_only=True
                )],
                [selected_id],
            )
            title_results = service.search_conversation_titles(
                "Conversation Foundry", tag_id=tag.tag_id
            )
            self.assertEqual([r.canonical_conversation_id for r in title_results], [selected_id])
            self.assertNotEqual(first.canonical_conversation_ids[0], selected_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
