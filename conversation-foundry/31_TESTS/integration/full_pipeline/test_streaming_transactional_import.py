from __future__ import annotations

import json
from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.errors import UnsupportedSourceError
from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.storage import LibraryStorage


def _conversation(index: int, *, content_type: str = "text", text_size: int = 1024) -> dict:
    node_id = f"node-{index:05d}"
    content = {
        "content_type": content_type,
        "parts": [f"message-{index}-" + ("x" * text_size)] if content_type == "text" else [],
    }
    return {
        "id": f"conversation-{index:05d}",
        "title": f"Synthetic conversation {index}",
        "create_time": 1_700_000_000 + index,
        "update_time": 1_700_000_100 + index,
        "current_node": node_id,
        "mapping": {
            "root": {
                "id": "root",
                "parent": None,
                "children": [node_id],
                "message": None,
            },
            node_id: {
                "id": node_id,
                "parent": "root",
                "children": [],
                "message": {
                    "id": f"message-{index:05d}",
                    "author": {"role": "user"},
                    "create_time": 1_700_000_000 + index,
                    "content": content,
                },
            },
        },
    }


def _write_array(path: Path, records) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("[\n")
        first = True
        for record in records:
            if not first:
                handle.write(",\n")
            json.dump(record, handle, ensure_ascii=False, separators=(",", ":"))
            first = False
        handle.write("\n]\n")


class StreamingTransactionalImportTests(unittest.TestCase):
    def test_multi_chunk_export_imports_without_whole_file_materialization_contract(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "conversations.json"
            _write_array(source, (_conversation(index) for index in range(200)))
            self.assertGreater(source.stat().st_size, 64 * 1024)

            library = root / "library"
            result = ImportPipeline(library).import_chatgpt_synthetic_v1(source)
            self.assertEqual(result.conversation_count, 200)
            self.assertEqual(result.message_count, 200)
            self.assertEqual(len(result.canonical_conversation_ids), 200)
            self.assertEqual(LibraryStorage(library).integrity_check(), "ok")

            last = LibraryStorage(library).retrieve_conversation(
                result.canonical_conversation_ids[-1]
            )
            self.assertEqual(
                last.conversation.source_conversation_id,
                "conversation-00199",
            )
            self.assertTrue(last.conversation.messages[0].content_text.endswith("x" * 1024))

    def test_midstream_unsupported_record_rolls_back_database_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "conversations.json"
            _write_array(
                source,
                [
                    _conversation(0),
                    _conversation(1),
                    _conversation(2, content_type="image_asset_pointer"),
                ],
            )
            library = root / "library"
            with self.assertRaises(UnsupportedSourceError):
                ImportPipeline(library).import_chatgpt_synthetic_v1(source)

            database = library / "library.sqlite3"
            self.assertTrue(database.is_file())
            with closing(sqlite3.connect(database)) as connection:
                for table in ("imports", "conversations", "messages"):
                    count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                    self.assertEqual(count, 0, table)

            preserved = list((library / "source_exports").glob("*/original_payload/conversations.json"))
            self.assertEqual(len(preserved), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
