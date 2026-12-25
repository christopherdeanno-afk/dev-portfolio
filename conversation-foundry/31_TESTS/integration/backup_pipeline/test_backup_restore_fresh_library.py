from __future__ import annotations

import json
import shutil
import stat
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from conversation_foundry.backup import LibraryBackupManager, restore_backup
from conversation_foundry.errors import RestoreError
from conversation_foundry.hashing import sha256_file
from conversation_foundry.organization import LibraryOrganizer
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


class BackupRestoreFreshLibraryTests(unittest.TestCase):
    def _build_library(self, root: Path) -> tuple[Path, dict[str, object]]:
        library = root / "original_library"
        first = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)

        records = json.loads(FIXTURE.read_text(encoding="utf-8"))
        records[0]["id"] = "fixture-conversation-backup-002"
        records[0]["title"] = "Conversation Foundry Backup Twin"
        second_source = root / "second_conversations.json"
        second_source.write_text(json.dumps(records), encoding="utf-8")
        second = ImportPipeline(library).import_chatgpt_synthetic_v1(second_source)

        organizer = LibraryOrganizer(library)
        tag = organizer.create_tag("Keep Forever")
        parent = organizer.create_folder("Projects")
        child = organizer.create_folder("Foundry", parent_folder_id=parent.folder_id)
        selected = second.canonical_conversation_ids[0]
        organizer.assign_tag(selected, tag.tag_id)
        organizer.assign_folder(selected, child.folder_id)
        organizer.favorite(selected)
        SearchIndexManager(library).rebuild()

        storage = LibraryStorage(library)
        expected = {
            "summary": asdict(storage.library_summary()),
            "imports": [asdict(item) for item in storage.list_imports()],
            "conversations": [asdict(item) for item in storage.list_conversations()],
            "tags": [asdict(item) for item in organizer.list_tags()],
            "folders": [asdict(item) for item in organizer.list_folders()],
            "favorites": [asdict(item) for item in organizer.list_favorites()],
            "selected": selected,
            "source_hashes": {
                item.preserved_relative_path: sha256_file(library / item.preserved_relative_path)
                for item in (first.receipt, second.receipt)
            },
        }
        return library, expected

    def test_fresh_restore_preserves_identity_organization_custody_and_searchability(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library, expected = self._build_library(root)
            backup = root / "portable_recovery.cfbackup"
            backup_summary = LibraryBackupManager(library).create(backup)

            shutil.rmtree(library)
            self.assertFalse(library.exists())
            restored = root / "restored_library"
            result = restore_backup(backup, restored)

            self.assertTrue(restored.is_dir())
            self.assertTrue(result.search_index_current)
            self.assertEqual(result.archive_sha256, backup_summary.archive_sha256)
            storage = LibraryStorage(restored)
            organizer = LibraryOrganizer(restored)
            self.assertEqual(storage.integrity_check(), "ok")
            self.assertEqual(asdict(storage.library_summary()), expected["summary"])
            self.assertEqual([asdict(item) for item in storage.list_imports()], expected["imports"])
            self.assertEqual([asdict(item) for item in storage.list_conversations()], expected["conversations"])
            self.assertEqual([asdict(item) for item in organizer.list_tags()], expected["tags"])
            self.assertEqual([asdict(item) for item in organizer.list_folders()], expected["folders"])
            self.assertEqual([asdict(item) for item in organizer.list_favorites()], expected["favorites"])

            for relative, expected_hash in expected["source_hashes"].items():
                restored_source = restored / relative
                self.assertEqual(sha256_file(restored_source), expected_hash)
                self.assertFalse(bool(restored_source.stat().st_mode & stat.S_IWUSR))

            service = SearchService(restored)
            all_results = service.search_messages("survives normalization")
            self.assertEqual(len(all_results), 2)
            filtered = service.search_messages("survives normalization", favorites_only=True)
            self.assertEqual([item.canonical_conversation_id for item in filtered], [expected["selected"]])
            status = SearchIndexManager(restored).status()
            self.assertTrue(status.is_current)

    def test_restore_refuses_existing_target_without_touching_it(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library, _ = self._build_library(root)
            backup = root / "backup.cfbackup"
            LibraryBackupManager(library).create(backup)
            target = root / "existing"
            target.mkdir()
            marker = target / "do_not_touch.txt"
            marker.write_text("preserve me", encoding="utf-8")

            with self.assertRaises(RestoreError):
                restore_backup(backup, target)
            self.assertEqual(marker.read_text(encoding="utf-8"), "preserve me")


if __name__ == "__main__":
    unittest.main(verbosity=2)
