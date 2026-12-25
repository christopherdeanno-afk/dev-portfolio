from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.pipeline import ImportPipeline

ROOT = Path(__file__).resolve().parents[3]
SOURCE_ROOT = ROOT / "51_PRODUCT_SOURCE" / "src"
FIXTURE = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "minimal" / "conversations.json"


class ExportCliTests(unittest.TestCase):
    def _run(self, *args: str) -> dict[str, object]:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(SOURCE_ROOT)
        completed = subprocess.run(
            [sys.executable, "-m", "conversation_foundry", *args],
            check=True,
            text=True,
            capture_output=True,
            env=env,
        )
        return json.loads(completed.stdout)

    def test_export_and_verify_cli_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library = root / "library"
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            archive = root / "library.cfcanonical"
            created = self._run(
                "export-canonical", "--library", str(library), "--output", str(archive)
            )
            verified = self._run("verify-canonical-export", "--archive", str(archive))
            self.assertEqual(created["archive_sha256"], verified["archive_sha256"])
            self.assertEqual(created["conversation_count"], 1)
            self.assertEqual(created["message_count"], 3)

    def test_import_canonical_cli_reconstructs_fresh_library(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library_a = root / "library_a"
            ImportPipeline(library_a).import_chatgpt_synthetic_v1(FIXTURE)
            archive = root / "library.cfcanonical"
            self._run("export-canonical", "--library", str(library_a), "--output", str(archive))

            library_b = root / "library_b"
            imported = self._run("import-canonical", "--archive", str(archive), "--library", str(library_b))
            self.assertTrue(imported["search_index_current"])
            self.assertEqual(imported["conversation_count"], 1)
            self.assertEqual(imported["message_count"], 3)

            reexport = root / "reexport.cfcanonical"
            self._run("export-canonical", "--library", str(library_b), "--output", str(reexport))
            self.assertEqual(archive.read_bytes(), reexport.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
