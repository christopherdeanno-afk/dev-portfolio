from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from conversation_foundry.desktop_contracts import DesktopPathSelection, detect_desktop_platform


class DesktopContractsTests(unittest.TestCase):
    def test_platform_labels_are_explicit(self) -> None:
        self.assertEqual(detect_desktop_platform("linux").reveal_action_label, "Show in File Manager")
        self.assertEqual(detect_desktop_platform("win32").file_manager_label, "File Explorer")
        self.assertEqual(detect_desktop_platform("darwin").reveal_action_label, "Reveal in Finder")

    def test_desktop_paths_must_be_absolute(self) -> None:
        with self.assertRaisesRegex(ValueError, "absolute"):
            DesktopPathSelection("relative.txt", "drag_drop").as_path()

    def test_known_absolute_selection_can_require_existence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "sample.txt"
            path.write_text("sample", encoding="utf-8")
            resolved = DesktopPathSelection(str(path), "native_open_dialog").as_path(must_exist=True)
            self.assertEqual(resolved, path)

    def test_unknown_origin_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported selection origin"):
            DesktopPathSelection("/tmp/example", "invented_origin").as_path()  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main(verbosity=2)
