from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from conversation_foundry.desktop_api import DesktopAPIError, DesktopOperationDispatcher


class DesktopAPITests(unittest.TestCase):
    def setUp(self) -> None:
        self.dispatcher = DesktopOperationDispatcher()

    def test_operation_registry_is_explicit_and_has_no_reflection_escape(self) -> None:
        operations = self.dispatcher.operation_names
        self.assertIn("system.health", operations)
        self.assertIn("asset.ingest_selected_file", operations)
        self.assertNotIn("python.eval", operations)
        self.assertNotIn("shell.execute", operations)

    def test_unknown_operation_fails_closed(self) -> None:
        with self.assertRaises(DesktopAPIError) as caught:
            self.dispatcher.dispatch("python.eval", {"code": "1+1"})
        self.assertEqual(caught.exception.code, "unsupported_operation")

    def test_health_claims_stdio_and_no_network_listener(self) -> None:
        health = self.dispatcher.dispatch("system.health", {})
        self.assertEqual(health["transport"], "stdio_jsonl")
        self.assertFalse(health["network_listener"])

    def test_asset_ingest_requires_absolute_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            self.dispatcher.dispatch("vault.initialize", {"library": str(library)})
            with self.assertRaises(DesktopAPIError) as caught:
                self.dispatcher.dispatch(
                    "asset.ingest_selected_file",
                    {"library": str(library), "source": "relative.txt", "selection_origin": "drag_drop"},
                )
            self.assertEqual(caught.exception.code, "invalid_path_selection")


if __name__ == "__main__":
    unittest.main(verbosity=2)
