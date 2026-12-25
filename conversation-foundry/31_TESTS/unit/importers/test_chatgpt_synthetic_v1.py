from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.errors import MalformedSourceError, UnsupportedSourceError
from conversation_foundry.providers import chatgpt

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class ChatGPTSyntheticV1ParserTests(unittest.TestCase):
    def test_minimal_fixture_parses_without_silent_text_loss(self) -> None:
        conversations = chatgpt.parse(FIXTURE)
        self.assertEqual(len(conversations), 1)
        conversation = conversations[0]
        self.assertEqual(conversation.source_conversation_id, "fixture-conversation-001")
        self.assertEqual(conversation.title, "Conversation Foundry First Fixture")
        self.assertEqual(len(conversation.messages), 3)
        self.assertEqual(
            [message.role for message in conversation.messages],
            ["user", "assistant", "assistant"],
        )
        self.assertEqual(
            conversation.messages[2].content_text,
            "Line one.\nLine two survives normalization.",
        )
        self.assertTrue(
            conversation.raw_record["fixture_unknown_field"]["must_remain_in_raw_record"]
        )

    def test_non_text_content_fails_closed(self) -> None:
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        fixture[0]["mapping"]["node-user-001"]["message"]["content"] = {
            "content_type": "image_asset_pointer",
            "parts": [],
        }
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "unsupported.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            with self.assertRaises(UnsupportedSourceError):
                chatgpt.parse(path)

    def test_wrong_top_level_shape_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "malformed.json"
            path.write_text('{"not": "a conversation array"}', encoding="utf-8")
            with self.assertRaises(MalformedSourceError):
                chatgpt.parse(path)

    def test_branching_fixture_preserves_all_text_nodes_and_parent_links(self) -> None:
        branching = (
            ROOT
            / "32_FIXTURES_AND_SYNTHETIC_DATA"
            / "synthetic_chatgpt_exports"
            / "branching"
            / "conversations.json"
        )
        conversation = chatgpt.parse(branching)[0]
        self.assertEqual(
            [message.source_node_id for message in conversation.messages],
            ["user-001", "assistant-branch-a", "assistant-branch-b"],
        )
        self.assertEqual(
            [message.parent_source_node_id for message in conversation.messages],
            ["root", "user-001", "user-001"],
        )
        self.assertEqual(conversation.current_node_id, "assistant-branch-b")

    def test_duplicate_resolved_node_id_is_rejected(self) -> None:
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        mapping = fixture[0]["mapping"]
        mapping["duplicate-key"] = dict(mapping["node-user-001"])
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "duplicate-node.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            with self.assertRaises(MalformedSourceError):
                chatgpt.parse(path)

    def test_parent_cycle_is_rejected(self) -> None:
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        mapping = fixture[0]["mapping"]
        mapping["node-user-001"]["parent"] = "node-assistant-002"
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "cycle.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            with self.assertRaises(MalformedSourceError):
                chatgpt.parse(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
