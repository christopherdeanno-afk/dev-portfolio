from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from conversation_foundry.errors import MalformedSourceError, UnsupportedSourceError
from conversation_foundry.providers import chatgpt


def _message(node_id: str, parent: str | None, role: str, content: dict, index: int) -> dict:
    return {
        "id": node_id,
        "message": {
            "id": f"message-{node_id}",
            "author": {"role": role},
            "create_time": float(index + 1),
            "content": content,
            "metadata": {"pass06_fixture": True},
        },
        "parent": parent,
        "children": [],
    }


def _conversation_with_contents(contents: list[tuple[str, dict]]) -> dict:
    mapping: dict[str, dict] = {
        "root": {"id": "root", "message": None, "parent": None, "children": []}
    }
    parent = "root"
    for index, (role, content) in enumerate(contents):
        node_id = f"node-{index:03d}"
        node = _message(node_id, parent, role, content, index)
        mapping[parent]["children"].append(node_id)
        mapping[node_id] = node
        parent = node_id
    return {
        "id": "observed-shape-conversation",
        "title": "Observed shape fixture",
        "create_time": 1.0,
        "update_time": 2.0,
        "current_node": parent,
        "mapping": mapping,
    }


class ChatGPTObservedExportProfileTests(unittest.TestCase):
    def _write(self, payload: list[dict], path: Path) -> Path:
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_observed_content_types_have_explicit_text_projections(self) -> None:
        contents = [
            ("user", {"content_type": "text", "parts": ["plain", "text"]}),
            (
                "assistant",
                {
                    "content_type": "code",
                    "language": "python",
                    "response_format_name": None,
                    "text": "print('hello')",
                },
            ),
            ("tool", {"content_type": "execution_output", "text": "hello"}),
            ("assistant", {"content_type": "reasoning_recap", "content": "recap"}),
            (
                "assistant",
                {
                    "content_type": "thoughts",
                    "source_analysis_msg_id": "analysis-id",
                    "thoughts": [{"summary": "summary", "content": "thought body"}],
                },
            ),
            (
                "user",
                {
                    "content_type": "multimodal_text",
                    "parts": [
                        "caption",
                        {
                            "content_type": "image_asset_pointer",
                            "asset_pointer": "file-service://redacted",
                            "size_bytes": 123,
                            "width": 10,
                            "height": 10,
                            "fovea": None,
                            "metadata": {},
                        },
                        {
                            "content_type": "audio_transcription",
                            "text": "spoken words",
                            "direction": "in",
                            "decoding_id": "redacted",
                            "expiry_datetime": None,
                        },
                        {
                            "content_type": "audio_asset_pointer",
                            "asset_pointer": "file-service://redacted-audio",
                            "size_bytes": 99,
                            "metadata": {},
                        },
                        {
                            "content_type": "real_time_user_audio_video_asset_pointer",
                            "asset_pointer": "file-service://redacted-av",
                            "frames_asset_pointers": [],
                            "video_container_asset_pointer": None,
                            "audio_asset_pointer": None,
                            "audio_start_timestamp": 0,
                            "format": "video",
                            "size_bytes": 456,
                            "metadata": {},
                        },
                    ],
                },
            ),
            (
                "tool",
                {
                    "content_type": "sonic_webpage",
                    "url": "https://example.invalid/page",
                    "domain": "example.invalid",
                    "title": "Page title",
                    "text": "Page body",
                    "snippet": "Page snippet",
                    "pub_date": None,
                    "crawl_date": None,
                    "pub_timestamp": None,
                    "ref_id": "ref-redacted",
                },
            ),
            (
                "tool",
                {
                    "content_type": "tether_quote",
                    "url": "https://example.invalid/quote",
                    "domain": "example.invalid",
                    "text": "Quoted text",
                    "title": "Quote title",
                    "tether_id": None,
                },
            ),
            (
                "tool",
                {
                    "content_type": "tether_browsing_display",
                    "result": "Browsing result",
                    "summary": "Browsing summary",
                    "assets": None,
                    "tether_id": None,
                },
            ),
        ]
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(
                [_conversation_with_contents(contents)], Path(temporary) / "conversations.json"
            )
            conversation = chatgpt.parse(path)[0]

        projected = [message.content_text for message in conversation.messages]
        self.assertEqual(projected[0], "plain\ntext")
        self.assertEqual(projected[1], "print('hello')")
        self.assertEqual(projected[2], "hello")
        self.assertEqual(projected[3], "recap")
        self.assertEqual(projected[4], "summary\nthought body")
        self.assertEqual(
            projected[5],
            "caption\n[image asset]\nspoken words\n[audio asset]\n[audio/video asset]",
        )
        self.assertEqual(
            projected[6],
            "Page title\nPage body\nPage snippet\nhttps://example.invalid/page",
        )
        self.assertEqual(
            projected[7], "Quote title\nQuoted text\nhttps://example.invalid/quote"
        )
        self.assertEqual(projected[8], "Browsing result\nBrowsing summary")

    def test_unknown_content_type_still_fails_closed(self) -> None:
        payload = [
            _conversation_with_contents(
                [("assistant", {"content_type": "future_unknown_type", "value": "x"})]
            )
        ]
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(payload, Path(temporary) / "conversations.json")
            with self.assertRaises(UnsupportedSourceError):
                chatgpt.parse(path)

    def test_unknown_multimodal_part_type_still_fails_closed(self) -> None:
        payload = [
            _conversation_with_contents(
                [
                    (
                        "user",
                        {
                            "content_type": "multimodal_text",
                            "parts": [{"content_type": "future_asset", "value": "x"}],
                        },
                    )
                ]
            )
        ]
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(payload, Path(temporary) / "conversations.json")
            with self.assertRaises(UnsupportedSourceError):
                chatgpt.parse(path)

    def test_deep_parent_chain_does_not_depend_on_python_recursion_limit(self) -> None:
        count = 1800
        contents = [("user", {"content_type": "text", "parts": [f"message {i}"]}) for i in range(count)]
        payload = [_conversation_with_contents(contents)]
        with tempfile.TemporaryDirectory() as temporary:
            path = self._write(payload, Path(temporary) / "conversations.json")
            conversation = chatgpt.parse(path)[0]
        self.assertEqual(len(conversation.messages), count)
        self.assertEqual(conversation.messages[0].content_text, "message 0")
        self.assertEqual(conversation.messages[-1].content_text, f"message {count - 1}")

    def test_nested_conversations_json_inside_zip_streams_directly(self) -> None:
        payload = [_conversation_with_contents([("user", {"content_type": "text", "parts": ["zip hello"]})])]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive_path = root / "chatgpt-export.zip"
            with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr("export-folder/conversations.json", json.dumps(payload))
                archive.writestr("export-folder/chat.html", "not parsed")
            conversation = chatgpt.parse(archive_path)[0]
        self.assertEqual(conversation.source_conversation_id, "observed-shape-conversation")
        self.assertEqual(conversation.messages[0].content_text, "zip hello")

    def test_zip_with_multiple_conversations_members_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            archive_path = Path(temporary) / "ambiguous.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("a/conversations.json", "[]")
                archive.writestr("b/conversations.json", "[]")
            with self.assertRaises(MalformedSourceError):
                chatgpt.parse(archive_path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
