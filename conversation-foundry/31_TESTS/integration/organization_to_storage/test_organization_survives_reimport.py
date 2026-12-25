from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from conversation_foundry.organization import LibraryOrganizer
from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.storage import LibraryStorage

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "minimal" / "conversations.json"


class OrganizationPersistenceIntegrationTests(unittest.TestCase):
    def test_organization_survives_exact_reimport_because_identity_is_reused(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            first = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            conversation_id = first.canonical_conversation_ids[0]

            organizer = LibraryOrganizer(library)
            tag = organizer.create_tag("Foundry")
            folder = organizer.create_folder("Projects")
            organizer.assign_tag(conversation_id, tag.tag_id)
            organizer.assign_folder(conversation_id, folder.folder_id)
            organizer.favorite(conversation_id)

            second = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            self.assertEqual(second.canonical_conversation_ids[0], conversation_id)
            self.assertEqual(second.reused_conversation_count, 1)
            self.assertEqual(LibraryStorage(library).library_summary().unique_conversation_count, 1)
            self.assertEqual(organizer.list_conversation_tags(conversation_id)[0].name, "Foundry")
            self.assertEqual(organizer.list_folders()[0].conversation_count, 1)
            self.assertEqual(organizer.list_favorites()[0].canonical_conversation_id, conversation_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
