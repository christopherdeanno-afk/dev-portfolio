from __future__ import annotations

import json
import unittest

from conversation_foundry.sidecar_protocol import (
    MAX_REQUEST_BYTES,
    SidecarProtocolError,
    encode_response,
    make_request,
    parse_request_line,
    success_response,
)


class SidecarProtocolTests(unittest.TestCase):
    def test_canonical_request_round_trip(self) -> None:
        request = parse_request_line(make_request("req-1", "system.health"))
        self.assertEqual(request.request_id, "req-1")
        self.assertEqual(request.operation, "system.health")
        self.assertEqual(request.params, {})

    def test_protocol_version_mismatch_fails_closed(self) -> None:
        payload = {
            "protocol": "conversation_foundry.desktop_ipc",
            "version": 999,
            "request_id": "req-1",
            "operation": "system.health",
            "params": {},
        }
        with self.assertRaisesRegex(SidecarProtocolError, "version"):
            parse_request_line(json.dumps(payload))

    def test_oversized_request_is_rejected_before_json_parse(self) -> None:
        with self.assertRaises(SidecarProtocolError) as caught:
            parse_request_line(b"{" + b"x" * MAX_REQUEST_BYTES + b"}")
        self.assertEqual(caught.exception.code, "request_too_large")

    def test_response_is_one_compact_json_line(self) -> None:
        encoded = encode_response(success_response("r", {"ok": True}))
        self.assertTrue(encoded.endswith(b"\n"))
        self.assertEqual(encoded.count(b"\n"), 1)
        payload = json.loads(encoded)
        self.assertEqual(payload["status"], "success")


if __name__ == "__main__":
    unittest.main(verbosity=2)
