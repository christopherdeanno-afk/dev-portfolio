from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.pipeline import ImportPipeline
from conversation_foundry.search import SearchIndexManager

ROOT = Path(__file__).resolve().parents[3]
SOURCE_ROOT = ROOT / "51_PRODUCT_SOURCE" / "src"
FIXTURE = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "synthetic_chatgpt_exports" / "minimal" / "conversations.json"


class BackupCliRestoreTests(unittest.TestCase):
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

    def test_backup_verify_restore_cli(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            library = root / "library"
            ImportPipeline(library).import_chatgpt_synthetic_v1(FIXTURE)
            SearchIndexManager(library).rebuild()
            archive = root / "library.cfbackup"
            restored = root / "restored"

            created = self._run("create-backup", "--library", str(library), "--output", str(archive))
            verified = self._run("verify-backup", "--archive", str(archive))
            result = self._run("restore-backup", "--archive", str(archive), "--library", str(restored))

            self.assertEqual(created["archive_sha256"], verified["archive_sha256"])
            self.assertEqual(created["archive_sha256"], result["archive_sha256"])
            self.assertTrue(result["search_index_current"])
            self.assertTrue((restored / "library.sqlite3").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
