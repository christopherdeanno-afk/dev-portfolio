from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from conversation_foundry.custody import SourceCustody
from conversation_foundry.errors import SourceCustodyError
from conversation_foundry.hashing import sha256_file

ROOT = Path(__file__).resolve().parents[3]
FIXTURE = (
    ROOT
    / "32_FIXTURES_AND_SYNTHETIC_DATA"
    / "synthetic_chatgpt_exports"
    / "minimal"
    / "conversations.json"
)


class SourceCustodyTests(unittest.TestCase):
    def test_preserve_records_verified_hash_without_absolute_source_path(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            receipt = SourceCustody().preserve(
                FIXTURE,
                library,
                provider_hint="chatgpt",
                format_profile_hint="synthetic_chatgpt_conversations_v1",
            )
            preserved = library / receipt.preserved_relative_path
            manifest = library / receipt.manifest_relative_path
            self.assertEqual(receipt.source_sha256, sha256_file(FIXTURE))
            self.assertEqual(receipt.source_sha256, sha256_file(preserved))
            payload = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(payload["source_filename"], "conversations.json")
            self.assertNotIn(str(FIXTURE.parent), manifest.read_text(encoding="utf-8"))

    @unittest.skipUnless(hasattr(os, "symlink"), "symlink support unavailable")
    def test_symlink_source_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            link = temporary_path / "link.json"
            link.symlink_to(FIXTURE)
            with self.assertRaises(SourceCustodyError):
                SourceCustody().preserve(
                    link,
                    temporary_path / "library",
                    provider_hint="chatgpt",
                    format_profile_hint="synthetic_chatgpt_conversations_v1",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
