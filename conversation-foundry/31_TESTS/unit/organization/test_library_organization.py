from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from conversation_foundry.errors import OrganizationConflictError, OrganizationValidationError
from conversation_foundry.organization import LibraryOrganizer
from conversation_foundry.pipeline import ImportPipeline

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "minimal" / "conversations.json"


class LibraryOrganizationTests(unittest.TestCase):
    def _library_with_conversation(self, temporary: str) -> tuple[Path, str]:
        library = Path(temporary) / "library"
        result = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
        return library, result.canonical_conversation_ids[0]

    def test_tags_are_casefold_unique_and_assignment_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library, conversation_id = self._library_with_conversation(temporary)
            organizer = LibraryOrganizer(library)
            tag = organizer.create_tag("Important")
            with self.assertRaises(OrganizationConflictError):
                organizer.create_tag(" important ")

            organizer.assign_tag(conversation_id, tag.tag_id)
            organizer.assign_tag(conversation_id, tag.tag_id)
            tags = organizer.list_conversation_tags(conversation_id)
            self.assertEqual(len(tags), 1)
            self.assertEqual(tags[0].name, "Important")
            self.assertEqual(organizer.list_tags()[0].conversation_count, 1)

            renamed = organizer.rename_tag(tag.tag_id, "Keep")
            self.assertEqual(renamed.name, "Keep")
            organizer.remove_tag(conversation_id, tag.tag_id)
            self.assertEqual(organizer.list_conversation_tags(conversation_id), ())
            organizer.delete_tag(tag.tag_id)
            self.assertEqual(organizer.list_tags(), ())

    def test_blank_control_and_oversize_names_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library, _ = self._library_with_conversation(temporary)
            organizer = LibraryOrganizer(library)
            for invalid in ("   ", "bad\nname", "x" * 129):
                with self.subTest(invalid=repr(invalid)):
                    with self.assertRaises(OrganizationValidationError):
                        organizer.create_tag(invalid)

    def test_nested_folders_reject_cycles_and_duplicate_sibling_names(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library, conversation_id = self._library_with_conversation(temporary)
            organizer = LibraryOrganizer(library)
            root = organizer.create_folder("Projects")
            child = organizer.create_folder("Foundry", parent_folder_id=root.folder_id)
            grandchild = organizer.create_folder("Passes", parent_folder_id=child.folder_id)

            with self.assertRaises(OrganizationConflictError):
                organizer.create_folder(" foundry ", parent_folder_id=root.folder_id)
            with self.assertRaises(OrganizationConflictError):
                organizer.move_folder(root.folder_id, grandchild.folder_id)

            organizer.assign_folder(conversation_id, child.folder_id)
            by_id = {folder.folder_id: folder for folder in organizer.list_folders()}
            self.assertEqual(by_id[child.folder_id].conversation_count, 1)
            self.assertEqual(by_id[root.folder_id].child_count, 1)
            with self.assertRaises(OrganizationConflictError):
                organizer.delete_folder(root.folder_id)
            with self.assertRaises(OrganizationConflictError):
                organizer.delete_folder(child.folder_id)

            organizer.unassign_folder(conversation_id)
            organizer.delete_folder(grandchild.folder_id)
            organizer.delete_folder(child.folder_id)
            organizer.delete_folder(root.folder_id)
            self.assertEqual(organizer.list_folders(), ())

    def test_favorite_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library, conversation_id = self._library_with_conversation(temporary)
            organizer = LibraryOrganizer(library)
            organizer.favorite(conversation_id)
            organizer.favorite(conversation_id)
            favorites = organizer.list_favorites()
            self.assertEqual(len(favorites), 1)
            self.assertEqual(favorites[0].canonical_conversation_id, conversation_id)
            organizer.unfavorite(conversation_id)
            self.assertEqual(organizer.list_favorites(), ())


if __name__ == "__main__":
    unittest.main(verbosity=2)
