from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from conversation_foundry.errors import ExportValidationError
from conversation_foundry.exporting import CanonicalExporter, verify_canonical_export
from conversation_foundry.organization import LibraryOrganizer
from conversation_foundry.pipeline import ImportPipeline

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class CanonicalExportTests(unittest.TestCase):
    def _organized_library(self, temporary: str) -> tuple[Path, str]:
        library = Path(temporary) / "library"
        result = ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
        conversation_id = result.canonical_conversation_ids[0]
        organizer = LibraryOrganizer(library)
        tag = organizer.create_tag("Portable")
        root_folder = organizer.create_folder("Projects")
        folder = organizer.create_folder("Foundry", parent_folder_id=root_folder.folder_id)
        organizer.assign_tag(conversation_id, tag.tag_id)
        organizer.assign_folder(conversation_id, folder.folder_id)
        organizer.favorite(conversation_id)
        return library, conversation_id

    def test_canonical_export_is_deterministic_and_contains_bounded_logical_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library, conversation_id = self._organized_library(temporary)
            first = root / "first.cfcanonical"
            second = root / "second.cfcanonical"

            first_summary = CanonicalExporter(library).export(first)
            second_summary = CanonicalExporter(library).export(second)

            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertEqual(first_summary.archive_sha256, second_summary.archive_sha256)
            self.assertEqual(first_summary.conversation_count, 1)
            self.assertEqual(first_summary.message_count, 3)
            self.assertEqual(first_summary.tag_count, 1)
            self.assertEqual(first_summary.folder_count, 2)
            self.assertEqual(first_summary.favorite_count, 1)

            with zipfile.ZipFile(first) as archive:
                self.assertEqual(set(archive.namelist()), {"manifest.json", "canonical_library.json"})
                manifest = json.loads(archive.read("manifest.json"))
                payload_bytes = archive.read("canonical_library.json")
                payload = json.loads(payload_bytes)

            self.assertEqual(
                hashlib.sha256(payload_bytes).hexdigest(),
                manifest["canonical_payload_sha256"],
            )
            self.assertEqual(payload["format"], "conversation_foundry_canonical_export")
            self.assertEqual(payload["format_version"], 1)
            self.assertEqual(payload["conversations"][0]["canonical_conversation_id"], conversation_id)
            self.assertEqual(payload["conversation_identities"][0]["canonical_conversation_id"], conversation_id)
            self.assertEqual(payload["tags"][0]["name"], "Portable")
            self.assertEqual(payload["folders"][1]["name"], "Foundry")
            self.assertEqual(payload["favorites"][0]["canonical_conversation_id"], conversation_id)
            self.assertNotIn("imports", payload)
            self.assertNotIn("source_exports", payload)
            self.assertIn("preserved_source_exports", payload["scope"]["excludes"])
            self.assertIn("russian_doll_infrastructure", payload["scope"]["excludes"])

            verified = verify_canonical_export(first)
            self.assertEqual(verified.archive_sha256, first_summary.archive_sha256)

    def test_tampered_canonical_payload_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library, _ = self._organized_library(temporary)
            valid = root / "valid.cfcanonical"
            corrupt = root / "corrupt.cfcanonical"
            CanonicalExporter(library).export(valid)

            with zipfile.ZipFile(valid) as source, zipfile.ZipFile(corrupt, "w") as target:
                for info in source.infolist():
                    payload = source.read(info.filename)
                    if info.filename == "canonical_library.json":
                        payload = payload.replace(b"Portable", b"Tampered", 1)
                    target.writestr(info, payload)

            with self.assertRaises(ExportValidationError):
                verify_canonical_export(corrupt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
