from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.search import SearchIndexManager, SearchService
from conversation_foundry.storage import LibraryStorage


class ChatGPTExportZipPipelineTests(unittest.TestCase):
    def test_zip_source_is_preserved_imported_and_searchable(self) -> None:
        conversation = {
            "id": "real-shape-zip-001",
            "title": "ZIP observed profile",
            "create_time": 1.0,
            "update_time": 2.0,
            "current_node": "assistant",
            "mapping": {
                "root": {"id": "root", "message": None, "parent": None, "children": ["user"]},
                "user": {
                    "id": "user",
                    "message": {
                        "id": "msg-user",
                        "author": {"role": "user"},
                        "create_time": 1.0,
                        "content": {
                            "content_type": "multimodal_text",
                            "parts": [
                                "Need help with this image",
                                {
                                    "content_type": "image_asset_pointer",
                                    "asset_pointer": "file-service://redacted",
                                    "size_bytes": 10,
                                    "width": 1,
                                    "height": 1,
                                    "fovea": None,
                                    "metadata": {},
                                },
                            ],
                        },
                    },
                    "parent": "root",
                    "children": ["assistant"],
                },
                "assistant": {
                    "id": "assistant",
                    "message": {
                        "id": "msg-assistant",
                        "author": {"role": "assistant"},
                        "create_time": 2.0,
                        "content": {
                            "content_type": "code",
                            "language": "python",
                            "response_format_name": None,
                            "text": "def pass06_marker():\n    return 'real-profile'",
                        },
                    },
                    "parent": "user",
                    "children": [],
                },
            },
        }

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "chatgpt-export.zip"
            with zipfile.ZipFile(source, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("chatgpt-export/conversations.json", json.dumps([conversation]))
                archive.writestr("chatgpt-export/chat.html", "ignored")

            library = root / "library"
            result = ImportPipeline(library).import_chatgpt_export(source)
            self.assertEqual(result.conversation_count, 1)
            self.assertEqual(result.message_count, 2)
            self.assertEqual(result.verified_provider, "chatgpt")
            self.assertEqual(
                result.verified_format_profile, "chatgpt_conversations_json_observed_v1"
            )
            preserved = library / result.receipt.preserved_relative_path
            self.assertTrue(preserved.is_file())
            self.assertEqual(preserved.suffix, ".zip")

            status = SearchIndexManager(library).rebuild()
            self.assertTrue(status.is_current)
            results = SearchService(library).search_messages("pass06_marker")
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].role, "assistant")
            self.assertEqual(LibraryStorage(library).integrity_check(), "ok")


if __name__ == "__main__":
    unittest.main(verbosity=2)
