from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from conversation_foundry.canonical_import import import_canonical_archive
from conversation_foundry.exporting import CanonicalExporter
from conversation_foundry.organization import LibraryOrganizer
from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.search import SearchService

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "branching" / "conversations.json"


class CanonicalRoundTripTests(unittest.TestCase):
    def test_library_a_export_to_fresh_library_b_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library_a = root / "library_a"
            imported = ImportPipeline(library_a).import_chatgpt_synthetic_v1(FIXTURE)
            organizer = LibraryOrganizer(library_a)
            tag = organizer.create_tag("Round Trip")
            parent = organizer.create_folder("Archive")
            child = organizer.create_folder("Branching", parent_folder_id=parent.folder_id)
            for conversation_id in imported.canonical_conversation_ids:
                organizer.assign_tag(conversation_id, tag.tag_id)
                organizer.assign_folder(conversation_id, child.folder_id)
                organizer.favorite(conversation_id)

            archive_a = root / "a.cfcanonical"
            CanonicalExporter(library_a).export(archive_a)
            logical_hash_a = CanonicalExporter(library_a).state_sha256()

            library_b = root / "library_b"
            import_canonical_archive(archive_a, library_b)
            logical_hash_b = CanonicalExporter(library_b).state_sha256()
            archive_b = root / "b.cfcanonical"
            CanonicalExporter(library_b).export(archive_b)

            self.assertEqual(logical_hash_a, logical_hash_b)
            self.assertEqual(archive_a.read_bytes(), archive_b.read_bytes())
            self.assertEqual(len(LibraryOrganizer(library_b).list_favorites()), len(imported.canonical_conversation_ids))
            self.assertTrue(SearchService(library_b).search_messages("branch"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
