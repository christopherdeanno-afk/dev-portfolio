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
FIXTURE = ROOT / "32_FIXTURES_AND_SYNTHETIC_DATA" / "attachment_samples" / "sample.txt"


def request(request_id: str, operation: str, params: dict[str, object] | None = None) -> str:
    return json.dumps(
        {
            "protocol": "conversation_foundry.desktop_ipc",
            "version": 1,
            "request_id": request_id,
            "operation": operation,
            "params": params or {},
        },
        sort_keys=True,
    )


class SidecarIntegrationTests(unittest.TestCase):
    def _start(self) -> subprocess.Popen[str]:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(SOURCE_ROOT)
        return subprocess.Popen(
            [sys.executable, "-m", "conversation_foundry.sidecar_server", "--stdio"],
            cwd=ROOT,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )

    def _exchange(self, process: subprocess.Popen[str], line: str) -> dict[str, object]:
        assert process.stdin is not None
        assert process.stdout is not None
        process.stdin.write(line + "\n")
        process.stdin.flush()
        response = process.stdout.readline()
        self.assertTrue(response)
        return json.loads(response)

    def _stop(self, process: subprocess.Popen[str]) -> None:
        if process.stdin is not None and not process.stdin.closed:
            process.stdin.close()
        if process.poll() is None:
            process.wait(timeout=10)
        if process.stdout is not None and not process.stdout.closed:
            process.stdout.close()
        if process.stderr is not None and not process.stderr.closed:
            process.stderr.close()

    def test_sidecar_stays_alive_for_multiple_requests_and_exits_on_eof(self) -> None:
        process = self._start()
        try:
            health = self._exchange(process, request("h1", "system.health"))
            caps = self._exchange(process, request("h2", "system.capabilities"))
            self.assertEqual(health["status"], "success")
            self.assertEqual(caps["status"], "success")
            self.assertIsNone(process.poll())
            assert process.stdin is not None
            process.stdin.close()
            self.assertEqual(process.wait(timeout=10), 0)
        finally:
            if process.poll() is None and process.stdin is not None and not process.stdin.closed:
                process.stdin.close()
            if process.poll() is None:
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=10)
            if process.stdout is not None and not process.stdout.closed:
                process.stdout.close()
            if process.stderr is not None and not process.stderr.closed:
                process.stderr.close()

    def test_invalid_operation_returns_protocol_error_without_crashing_process(self) -> None:
        process = self._start()
        try:
            bad = self._exchange(process, request("bad", "python.eval", {"code": "1+1"}))
            good = self._exchange(process, request("good", "system.health"))
            self.assertEqual(bad["status"], "error")
            self.assertEqual(bad["error"]["code"], "unsupported_operation")  # type: ignore[index]
            self.assertEqual(good["status"], "success")
        finally:
            self._stop(process)

    def test_selected_file_can_enter_vault_and_be_searched_over_stdio(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            library = Path(temporary) / "library"
            process = self._start()
            try:
                initialized = self._exchange(
                    process,
                    request("v1", "vault.initialize", {"library": str(library), "selection_origin": "native_folder_dialog"}),
                )
                self.assertEqual(initialized["status"], "success")
                ingested = self._exchange(
                    process,
                    request(
                        "v2",
                        "asset.ingest_selected_file",
                        {
                            "library": str(library),
                            "source": str(FIXTURE),
                            "selection_origin": "drag_drop",
                            "managed_copy": True,
                        },
                    ),
                )
                self.assertEqual(ingested["status"], "success")
                searched = self._exchange(
                    process,
                    request("v3", "asset.search", {"library": str(library), "query": "copper highway notebook"}),
                )
                self.assertEqual(searched["status"], "success")
                self.assertEqual(len(searched["result"]), 1)  # type: ignore[arg-type]
            finally:
                self._stop(process)


if __name__ == "__main__":
    unittest.main(verbosity=2)
