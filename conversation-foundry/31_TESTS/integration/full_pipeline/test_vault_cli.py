from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE_ROOT = ROOT / "51_PRODUCT_SOURCE" / "src"
FIX = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "attachment_samples" / "sample.txt"


class VaultCliTests(unittest.TestCase):
    def _run(self, *args: str) -> object:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(SOURCE_ROOT)
        completed = subprocess.run(
            [sys.executable, "-m", "conversation_foundry", *args],
            cwd=ROOT,
            env=env,
            check=True,
            text=True,
            capture_output=True,
        )
        return json.loads(completed.stdout)

    def test_cli_can_initialize_ingest_search_and_describe_storage_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            init = self._run("init-vault", "--library", str(library))
            self.assertTrue(Path(init["vault_path"]).is_dir())
            ingested = self._run("ingest-file", "--library", str(library), "--source", str(FIX))
            self.assertEqual(ingested["asset"]["category"], "text")
            results = self._run("search-assets", "--library", str(library), "--query", "copper highway notebook")
            self.assertEqual(len(results), 1)
            capabilities = self._run("storage-provider-capabilities")
            google = next(item for item in capabilities if item["provider_id"] == "google_drive")
            self.assertFalse(google["implemented"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
