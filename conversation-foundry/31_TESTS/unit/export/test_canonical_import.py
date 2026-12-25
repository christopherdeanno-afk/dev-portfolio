from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from conversation_foundry.canonical_import import import_canonical_archive
from conversation_foundry.errors import CanonicalImportError
from conversation_foundry.exporting import CanonicalExporter
from conversation_foundry.organization import LibraryOrganizer
from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.search import SearchService
from conversation_foundry.storage import LibraryStorage

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "minimal" / "conversations.json"


def _canonical_bytes(payload: object) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def _rewrite_valid_archive(source: Path, destination: Path, mutator) -> None:
    with zipfile.ZipFile(source, "r") as archive:
        manifest = json.loads(archive.read("manifest.json"))
        payload = json.loads(archive.read("canonical_library.json"))
    mutator(payload)
    payload_bytes = _canonical_bytes(payload)
    manifest["canonical_payload_sha256"] = hashlib.sha256(payload_bytes).hexdigest()
    manifest_bytes = _canonical_bytes(manifest)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", manifest_bytes)
        archive.writestr("canonical_library.json", payload_bytes)


class CanonicalImportTests(unittest.TestCase):
    def _make_archive(self, temporary: str) -> tuple[Path, Path, str]:
        root = Path(temporary)
        source_library = root / "source_library"
        result = ImportPipeline(source_library).import_chatgpt_synthetic_v1(FIXTURE)
        conversation_id = result.canonical_conversation_ids[0]
        organizer = LibraryOrganizer(source_library)
        tag = organizer.create_tag("Portable")
        parent = organizer.create_folder("Projects")
        child = organizer.create_folder("Foundry", parent_folder_id=parent.folder_id)
        organizer.assign_tag(conversation_id, tag.tag_id)
        organizer.assign_folder(conversation_id, child.folder_id)
        organizer.favorite(conversation_id)
        archive = root / "ownership.cfcanonical"
        CanonicalExporter(source_library).export(archive)
        return source_library, archive, conversation_id

    def test_fresh_import_reconstructs_exact_logical_state_and_search(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source_library, archive, conversation_id = self._make_archive(temporary)
            source_hash = CanonicalExporter(source_library).state_sha256()
            target = Path(temporary) / "reconstructed"

            result = import_canonical_archive(archive, target)

            self.assertEqual(result.conversation_count, 1)
            self.assertEqual(result.message_count, 3)
            self.assertTrue(result.search_index_current)
            self.assertEqual(CanonicalExporter(target).state_sha256(), source_hash)
            self.assertEqual(LibraryStorage(target).integrity_check(), "ok")
            source_stored = LibraryStorage(source_library).retrieve_conversation(conversation_id)
            stored = LibraryStorage(target).retrieve_conversation(conversation_id)
            self.assertEqual(stored.conversation, source_stored.conversation)
            self.assertEqual(len(LibraryOrganizer(target).list_tags()), 1)
            self.assertEqual(len(LibraryOrganizer(target).list_folders()), 2)
            self.assertEqual(len(LibraryOrganizer(target).list_favorites()), 1)
            searchable_token = stored.conversation.messages[-1].content_text.split()[0]
            results = SearchService(target).search_messages(searchable_token)
            self.assertTrue(results)
            self.assertEqual(results[0].canonical_conversation_id, conversation_id)

            reexport = Path(temporary) / "reexport.cfcanonical"
            CanonicalExporter(target).export(reexport)
            self.assertEqual(archive.read_bytes(), reexport.read_bytes())

    def test_import_records_new_canonical_provenance_without_fabricating_provider_history(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            _, archive, _ = self._make_archive(temporary)
            target = Path(temporary) / "reconstructed"
            result = import_canonical_archive(archive, target)

            summary = LibraryStorage(target).library_summary()
            self.assertEqual(summary.providers, ("chatgpt",))
            imports = LibraryStorage(target).list_imports()
            self.assertEqual(len(imports), 1)
            self.assertEqual(imports[0].import_id, result.import_id)
            self.assertEqual(imports[0].provider, "conversation_foundry")
            self.assertEqual(imports[0].format_profile, "canonical_export_v1")
            preserved = list((target / "source_exports" / result.import_id / "original_payload").iterdir())
            self.assertEqual(len(preserved), 1)
            self.assertEqual(preserved[0].read_bytes(), archive.read_bytes())

    def test_empty_canonical_library_can_be_reconstructed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "empty_source"
            LibraryOrganizer(source).initialize()
            archive = root / "empty.cfcanonical"
            CanonicalExporter(source).export(archive)
            target = root / "empty_target"
            result = import_canonical_archive(archive, target)
            self.assertEqual(result.conversation_count, 0)
            self.assertEqual(result.message_count, 0)
            self.assertTrue(result.search_index_current)
            self.assertEqual(LibraryStorage(target).library_summary().providers, ())
            reexport = root / "empty_reexport.cfcanonical"
            CanonicalExporter(target).export(reexport)
            self.assertEqual(archive.read_bytes(), reexport.read_bytes())

    def test_existing_target_is_refused_without_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            _, archive, _ = self._make_archive(temporary)
            target = Path(temporary) / "existing"
            target.mkdir()
            sentinel = target / "sentinel.txt"
            sentinel.write_text("untouched", encoding="utf-8")
            with self.assertRaises(CanonicalImportError):
                import_canonical_archive(archive, target)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "untouched")
            self.assertEqual(set(target.iterdir()), {sentinel})

    def test_semantically_invalid_but_rehashed_archive_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            _, archive, _ = self._make_archive(temporary)
            corrupt = Path(temporary) / "semantic_corrupt.cfcanonical"
            def mutate(payload):
                payload["messages"][0]["canonical_conversation_id"] = "missing-conversation"
            _rewrite_valid_archive(archive, corrupt, mutate)
            target = Path(temporary) / "must_not_exist"
            with self.assertRaises(CanonicalImportError):
                import_canonical_archive(corrupt, target)
            self.assertFalse(target.exists())

    def test_folder_cycle_is_rejected_even_with_valid_archive_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            _, archive, _ = self._make_archive(temporary)
            corrupt = Path(temporary) / "cycle.cfcanonical"
            def mutate(payload):
                first, second = payload["folders"][:2]
                first["parent_folder_id"] = second["folder_id"]
                second["parent_folder_id"] = first["folder_id"]
            _rewrite_valid_archive(archive, corrupt, mutate)
            with self.assertRaises(CanonicalImportError):
                import_canonical_archive(corrupt, Path(temporary) / "target")


if __name__ == "__main__":
    unittest.main(verbosity=2)
