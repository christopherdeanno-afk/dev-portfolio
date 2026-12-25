from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

import chatgpt_export_probe as probe


def _record(index: int, *, content_type: str = "text") -> dict:
    text = f"SECRET_TEXT_{index}"
    return {
        "id": f"secret-id-{index}",
        "title": f"Secret title {index}",
        "mapping": {
            "root": {"id": "root", "parent": None, "message": None},
            f"node-{index}": {
                "id": f"node-{index}",
                "parent": "root",
                "message": {
                    "id": f"message-{index}",
                    "author": {"role": "user" if index % 2 == 0 else "assistant"},
                    "content": {
                        "content_type": content_type,
                        "parts": [text] if content_type == "text" else [{"asset": text}],
                    },
                },
            },
        },
    }


class ExportProbeTests(unittest.TestCase):
    def test_profile_omits_known_content_id_and_title_values(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "conversations.json"
            payload = [_record(0), _record(1, content_type="image_asset_pointer")]
            source.write_text(json.dumps(payload), encoding="utf-8")
            report = probe.build_profile(source)
            rendered = json.dumps(report, sort_keys=True)
            self.assertEqual(report["conversations_scanned"], 2)
            self.assertEqual(report["content_type_frequency"]["text"], 1)
            self.assertEqual(report["content_type_frequency"]["image_asset_pointer"], 1)
            self.assertNotIn("SECRET_TEXT_", rendered)
            self.assertNotIn("secret-id-", rendered)
            self.assertNotIn("Secret title", rendered)

    def test_extract_preserves_selected_record_values(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "conversations.json"
            payload = [_record(index) for index in range(5)]
            source.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            output = root / "sample.json"
            manifest = probe.extract_records(source, output, indexes=[1, 3])
            extracted = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(extracted, [payload[1], payload[3]])
            self.assertEqual(manifest["selected_zero_based_indexes"], [1, 3])
            self.assertTrue((root / "sample.json.manifest.json").is_file())

    def test_extract_first_stops_after_requested_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "conversations.json"
            payload = [_record(index) for index in range(4)]
            source.write_text(json.dumps(payload), encoding="utf-8")
            output = root / "first.json"
            manifest = probe.extract_records(source, output, first=2)
            self.assertEqual(manifest["selected_zero_based_indexes"], [0, 1])
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), payload[:2])

    def test_zip_source_streams_conversations_member_without_extraction(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            payload = [_record(0), _record(1)]
            archive_path = root / "chatgpt-export.zip"
            with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr(
                    "export/conversations.json",
                    json.dumps(payload, ensure_ascii=False),
                )
                archive.writestr("export/other.txt", "ignored")

            report = probe.build_profile(archive_path)
            self.assertEqual(report["source_container"], "zip")
            self.assertEqual(report["source_member"], "export/conversations.json")
            self.assertEqual(report["conversations_scanned"], 2)

            output = root / "sample.json"
            manifest = probe.extract_records(archive_path, output, indexes=[1])
            self.assertEqual(manifest["source_container"], "zip")
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), [payload[1]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
