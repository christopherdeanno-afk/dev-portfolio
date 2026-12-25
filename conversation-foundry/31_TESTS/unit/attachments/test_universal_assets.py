from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from conversation_foundry.assets import AssetError, AssetManager
from conversation_foundry.file_types import detect_file_type
from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.storage_providers import StorageProviderRegistry

ROOT = Path(__file__).resolve().parents[3]
FIX = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "attachment_samples"
CHAT = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "minimal" / "conversations.json"


class UniversalAssetTests(unittest.TestCase):
    def test_vault_is_created_as_human_navigable_presentation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            vault = AssetManager(library).initialize_vault()
            for relative in (
                "Inbox/Drop_Files_Here", "Files/Documents", "Files/Markdown", "Files/Text",
                "Files/PDFs", "Files/EPUBs", "Files/Source_Code", "Files/Images", "Files/Audio",
                "Files/Video", "Files/Archives", "Files/Data", "Files/Unknown",
                "External_Locations/Cloud_References", "System/Manifests",
            ):
                self.assertTrue((vault / relative).is_dir(), relative)
            info = json.loads((vault / "VAULT_INFO.json").read_text(encoding="utf-8"))
            self.assertTrue(info["human_navigation_is_not_database_identity"])

    def test_common_text_formats_are_preserved_extracted_and_searchable(self) -> None:
        cases = {
            "sample.txt": "copper highway notebook",
            "sample.md": "amber gearbox memory",
            "sample.json": "violet deterministic ledger",
            "sample.jsonl": "silver compass",
            "sample.csv": "crimson spreadsheet beacon",
            "sample.tsv": "teal tabular lantern",
            "sample.html": "indigo browser archive",
            "sample.xml": "orange structured archive",
            "sample.py": "emerald source code anchor",
            "sample.epub": "magenta book archive compass",
            "sample.pdf": "cobalt paper compass",
        }
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            manager = AssetManager(library)
            for filename, phrase in cases.items():
                with self.subTest(filename=filename):
                    result = manager.ingest_file(FIX / filename)
                    self.assertEqual(result.asset.extraction_state, "extracted")
                    self.assertTrue((manager.vault.root / result.vault_relative_path).is_file())
                    matches = manager.search(phrase)
                    self.assertIn(result.asset.asset_id, [item.asset_id for item in matches])
            self.assertEqual(manager.verify_managed_locations(), len(cases))

    def test_binary_media_and_unknown_are_preserved_without_fake_text_support(self) -> None:
        expected = {
            "sample.png": "image",
            "sample.wav": "audio",
            "sample.mp4": "video",
            "sample.weirdbin": "unknown",
        }
        with tempfile.TemporaryDirectory() as temporary:
            manager = AssetManager(Path(temporary) / "library")
            for filename, category in expected.items():
                with self.subTest(filename=filename):
                    result = manager.ingest_file(FIX / filename)
                    self.assertEqual(result.asset.category, category)
                    self.assertEqual(result.asset.extraction_state, "not_extractable")
                    self.assertEqual(result.asset.extracted_text_chars, 0)
                    self.assertTrue((manager.vault.root / result.vault_relative_path).is_file())
            self.assertEqual(manager.verify_managed_locations(), len(expected))

    def test_signature_detection_wins_over_misleading_extension(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            fake = Path(temporary) / "actually_pdf.bin"
            fake.write_bytes((FIX / "sample.pdf").read_bytes())
            info = detect_file_type(fake)
            self.assertEqual(info.category, "pdf")
            self.assertEqual(info.detection_basis, "signature")

    def test_same_bytes_deduplicate_into_one_asset_with_multiple_locations(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library = root / "library"
            first = root / "first.txt"
            second = root / "second.txt"
            payload = b"same bytes for asset identity"
            first.write_bytes(payload)
            second.write_bytes(payload)
            manager = AssetManager(library)
            one = manager.ingest_file(first)
            two = manager.ingest_file(second, managed_copy=False)
            self.assertFalse(one.deduplicated)
            self.assertTrue(two.deduplicated)
            self.assertEqual(one.asset.asset_id, two.asset.asset_id)
            self.assertEqual(len(manager.list_assets()), 1)
            locations = manager.list_locations(one.asset.asset_id)
            self.assertEqual({x.provider_id for x in locations}, {"local_managed", "local_external"})

    def test_asset_can_link_to_existing_conversation_and_message(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            imported = ImportPipeline(library).import_chatgpt_synthetic_v1(CHAT)
            conversation_id = imported.canonical_conversation_ids[0]
            with AssetManager(library).storage.connection() as connection:
                message_id = connection.execute(
                    "SELECT canonical_message_id FROM messages WHERE canonical_conversation_id=? ORDER BY sequence_index LIMIT 1",
                    (conversation_id,),
                ).fetchone()[0]
            manager = AssetManager(library)
            asset = manager.ingest_file(FIX / "sample.md", conversation_id=conversation_id, message_id=message_id)
            with manager.storage.connection() as connection:
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM asset_conversation_links WHERE asset_id=?", (asset.asset.asset_id,)).fetchone()[0], 1)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM asset_message_links WHERE asset_id=?", (asset.asset.asset_id,)).fetchone()[0], 1)

    def test_chat_import_creates_regenerable_human_readable_conversation_view(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            imported = ImportPipeline(library).import_chatgpt_synthetic_v1(CHAT)
            view_dir = library / "Foundry_Vault" / "Conversations" / "ChatGPT" / "Library"
            views = list(view_dir.glob("*.md"))
            self.assertEqual(len(views), 1)
            text = views[0].read_text(encoding="utf-8")
            self.assertIn(imported.canonical_conversation_ids[0], text)
            self.assertIn("survives normalization", text)
            index = json.loads((library / "Foundry_Vault" / "Conversations" / "_INDEX.json").read_text(encoding="utf-8"))
            self.assertEqual(len(index), 1)
            self.assertEqual(index[0]["canonical_conversation_id"], imported.canonical_conversation_ids[0])

    def test_invalid_link_is_refused_before_leaving_managed_copy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            manager = AssetManager(library)
            with self.assertRaises(AssetError):
                manager.ingest_file(FIX / "sample.txt", conversation_id="missing-conversation")
            managed = library / "Foundry_Vault" / "Files" / "Text" / "sample.txt"
            self.assertFalse(managed.exists())

    def test_oversize_text_is_preserved_but_extraction_is_deferred(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "oversize.txt"
            with source.open("wb") as handle:
                handle.seek(64 * 1024 * 1024)
                handle.write(b"x")
            manager = AssetManager(root / "library")
            result = manager.ingest_file(source, managed_copy=False)
            self.assertEqual(result.asset.category, "text")
            self.assertEqual(result.asset.extraction_state, "deferred_size_limit")
            self.assertEqual(result.asset.extracted_text_chars, 0)
            self.assertEqual(result.location.provider_id, "local_external")

    def test_malformed_extractable_file_is_still_preserved_and_hash_verifiable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "malformed.xml"
            source.write_text("<root><broken>", encoding="utf-8")
            manager = AssetManager(root / "library")
            result = manager.ingest_file(source)
            self.assertEqual(result.asset.category, "data")
            self.assertEqual(result.asset.extraction_state, "failed")
            self.assertEqual(result.asset.extracted_text_chars, 0)
            self.assertTrue((manager.vault.root / result.vault_relative_path).is_file())
            self.assertEqual(manager.verify_managed_locations(), 1)

    def test_epub_zip_bomb_style_member_is_preserved_but_not_extracted(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "oversized.epub"
            with zipfile.ZipFile(source, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("mimetype", b"application/epub+zip", compress_type=zipfile.ZIP_STORED)
                archive.writestr("META-INF/container.xml", b"<container/>")
                archive.writestr("oversized.xhtml", b"x" * (32 * 1024 * 1024 + 1))
            manager = AssetManager(root / "library")
            result = manager.ingest_file(source)
            self.assertEqual(result.asset.category, "epub")
            self.assertEqual(result.asset.extraction_state, "failed")
            self.assertEqual(result.asset.extracted_text_chars, 0)
            self.assertTrue((manager.vault.root / result.vault_relative_path).is_file())
            self.assertEqual(manager.verify_managed_locations(), 1)

    def test_storage_registry_exposes_cloud_hooks_without_implementing_them(self) -> None:
        capabilities = {item.provider_id: item for item in StorageProviderRegistry().capabilities()}
        self.assertTrue(capabilities["local_managed"].implemented)
        self.assertTrue(capabilities["local_external"].implemented)
        for provider in ("google_drive", "onedrive", "dropbox", "icloud_drive", "webdav", "s3_compatible", "backblaze_b2"):
            self.assertIn(provider, capabilities)
            self.assertFalse(capabilities[provider].implemented)
            self.assertTrue(capabilities[provider].network_required)


if __name__ == "__main__":
    unittest.main(verbosity=2)
