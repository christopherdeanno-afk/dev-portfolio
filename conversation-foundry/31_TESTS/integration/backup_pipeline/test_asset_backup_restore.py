from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from conversation_foundry.assets import AssetManager
from conversation_foundry.backup import LibraryBackupManager, restore_backup
from conversation_foundry.pipeline import ImportPipeline

ROOT = Path(__file__).resolve().parents[3]
CHAT = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "minimal" / "conversations.json"
FIX = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "attachment_samples"


class AssetBackupRestoreTests(unittest.TestCase):
    def test_managed_asset_bytes_and_registry_survive_fresh_restore(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library = root / "library_a"
            ImportPipeline(library).import_chatgpt_synthetic_v1(CHAT)
            manager = AssetManager(library)
            pdf = manager.ingest_file(FIX / "sample.pdf")
            markdown = manager.ingest_file(FIX / "sample.md")
            manager.write_human_manifest()
            backup = root / "backup.zip"
            LibraryBackupManager(library).create(backup)

            restored = root / "library_b"
            restore_backup(backup, restored)
            restored_manager = AssetManager(restored)
            self.assertEqual(restored_manager.verify_managed_locations(), 2)
            self.assertEqual({x.asset_id for x in restored_manager.list_assets()}, {pdf.asset.asset_id, markdown.asset.asset_id})
            self.assertEqual(len(restored_manager.search("cobalt paper compass")), 1)
            self.assertTrue((restored / "Foundry_Vault" / "System" / "Manifests" / "assets.jsonl").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
