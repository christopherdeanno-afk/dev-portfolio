from __future__ import annotations

import json
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path

from conversation_foundry.backup import LibraryBackupManager, verify_backup
from conversation_foundry.errors import BackupError, BackupValidationError
from conversation_foundry.pipeline import ImportPipeline

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class BackupArchiveTests(unittest.TestCase):
    def test_backup_contains_verified_database_and_preserved_source_custody(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library = root / "library"
            result = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            backup = root / "library.cfbackup"

            summary = LibraryBackupManager(library).create(backup)
            self.assertEqual(summary.conversation_count, 1)
            self.assertEqual(summary.message_count, 3)
            self.assertEqual(summary.import_count, 1)
            self.assertGreaterEqual(summary.source_file_count, 2)

            verified = verify_backup(backup)
            self.assertEqual(verified.archive_sha256, summary.archive_sha256)
            with zipfile.ZipFile(backup) as archive:
                manifest = json.loads(archive.read("backup_manifest.json"))
                names = set(archive.namelist())
            self.assertIn("library.sqlite3", names)
            self.assertIn(result.receipt.preserved_relative_path, names)
            self.assertIn(result.receipt.manifest_relative_path, names)
            source_entry = next(
                item for item in manifest["files"]
                if item["path"] == result.receipt.preserved_relative_path
            )
            self.assertTrue(source_entry["readonly"])
            self.assertEqual(source_entry["sha256"], result.receipt.source_sha256)

    def test_backup_destination_inside_library_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            with self.assertRaises(BackupError):
                LibraryBackupManager(library).create(library / "bad.cfbackup")

    def test_tampered_backup_member_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library = root / "library"
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            valid = root / "valid.cfbackup"
            corrupt = root / "corrupt.cfbackup"
            LibraryBackupManager(library).create(valid)

            with zipfile.ZipFile(valid) as source, zipfile.ZipFile(corrupt, "w") as target:
                for info in source.infolist():
                    payload = source.read(info.filename)
                    if info.filename == "library.sqlite3":
                        payload = payload[:-1] + bytes([payload[-1] ^ 0x01])
                    target.writestr(info, payload)

            with self.assertRaises(BackupValidationError):
                verify_backup(corrupt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
