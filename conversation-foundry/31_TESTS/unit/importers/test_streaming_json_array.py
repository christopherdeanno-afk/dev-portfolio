from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.streaming_json import (
    StreamingJsonError,
    iter_top_level_array_objects,
)


class StreamingJsonArrayTests(unittest.TestCase):
    def _write(self, temporary: str, text: str) -> Path:
        path = Path(temporary) / "source.json"
        path.write_text(text, encoding="utf-8")
        return path

    def test_objects_cross_tiny_chunk_boundaries_without_content_damage(self) -> None:
        payload = [
            {
                "id": "one",
                "text": "braces { } brackets [ ] quote \\\" and unicode 雪",
                "nested": {"array": [1, 2, {"x": "y"}]},
            },
            {"id": "two", "text": "second record"},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(
                temporary,
                "\ufeff" + json.dumps(payload, ensure_ascii=False),
            )
            decoded = list(iter_top_level_array_objects(path, chunk_size=7))
        self.assertEqual(decoded, payload)

    def test_empty_array_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(temporary, " [ \n ] \n")
            self.assertEqual(list(iter_top_level_array_objects(path, chunk_size=1)), [])

    def test_trailing_comma_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(temporary, '[{"id":"one"},]')
            with self.assertRaises(StreamingJsonError):
                list(iter_top_level_array_objects(path, chunk_size=2))

    def test_non_object_top_level_record_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(temporary, '[{"id":"one"}, 4]')
            with self.assertRaises(StreamingJsonError):
                list(iter_top_level_array_objects(path, chunk_size=3))

    def test_unclosed_record_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(temporary, '[{"id":"one"')
            with self.assertRaises(StreamingJsonError):
                list(iter_top_level_array_objects(path, chunk_size=4))

    def test_trailing_garbage_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(temporary, '[{"id":"one"}] garbage')
            with self.assertRaises(StreamingJsonError):
                list(iter_top_level_array_objects(path, chunk_size=5))


if __name__ == "__main__":
    unittest.main(verbosity=2)
