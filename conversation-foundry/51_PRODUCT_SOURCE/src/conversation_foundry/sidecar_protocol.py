"""Versioned, bounded JSON-lines protocol for the desktop Python sidecar."""

from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any, Mapping

from .desktop_contracts import SIDECAR_PROTOCOL_NAME, SIDECAR_PROTOCOL_VERSION

MAX_REQUEST_BYTES = 1_048_576
MAX_REQUEST_ID_CHARS = 128
MAX_OPERATION_CHARS = 128


class SidecarProtocolError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class SidecarRequest:
    request_id: str
    operation: str
    params: dict[str, Any]


@dataclass(frozen=True)
class SidecarResponse:
    request_id: str
    status: str
    result: Any | None = None
    error: dict[str, str] | None = None

    def to_mapping(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "protocol": SIDECAR_PROTOCOL_NAME,
            "version": SIDECAR_PROTOCOL_VERSION,
            "request_id": self.request_id,
            "status": self.status,
        }
        if self.status == "success":
            payload["result"] = self.result
        else:
            payload["error"] = self.error or {"code": "unknown_error", "message": "unknown error"}
        return payload


def _require_string(value: Any, name: str, *, max_chars: int) -> str:
    if not isinstance(value, str) or not value or len(value) > max_chars:
        raise SidecarProtocolError("invalid_request", f"{name} must be a non-empty string <= {max_chars} characters")
    return value


def parse_request_line(line: bytes | str) -> SidecarRequest:
    raw = line.encode("utf-8") if isinstance(line, str) else bytes(line)
    if len(raw) > MAX_REQUEST_BYTES:
        raise SidecarProtocolError("request_too_large", f"request exceeds {MAX_REQUEST_BYTES} bytes")
    try:
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SidecarProtocolError("invalid_utf8", "request must be UTF-8") from exc
    try:
        payload = json.loads(decoded)
    except json.JSONDecodeError as exc:
        raise SidecarProtocolError("invalid_json", "request must be one JSON object") from exc
    if not isinstance(payload, dict):
        raise SidecarProtocolError("invalid_request", "request must be a JSON object")
    if payload.get("protocol") != SIDECAR_PROTOCOL_NAME:
        raise SidecarProtocolError("protocol_mismatch", "unsupported protocol name")
    if payload.get("version") != SIDECAR_PROTOCOL_VERSION:
        raise SidecarProtocolError("version_mismatch", "unsupported protocol version")
    request_id = _require_string(payload.get("request_id"), "request_id", max_chars=MAX_REQUEST_ID_CHARS)
    operation = _require_string(payload.get("operation"), "operation", max_chars=MAX_OPERATION_CHARS)
    params = payload.get("params", {})
    if not isinstance(params, dict):
        raise SidecarProtocolError("invalid_request", "params must be a JSON object")
    return SidecarRequest(request_id=request_id, operation=operation, params=dict(params))


def encode_response(response: SidecarResponse) -> bytes:
    return (json.dumps(response.to_mapping(), ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")


def success_response(request_id: str, result: Any) -> SidecarResponse:
    return SidecarResponse(request_id=request_id, status="success", result=result)


def error_response(request_id: str, code: str, message: str) -> SidecarResponse:
    return SidecarResponse(request_id=request_id, status="error", error={"code": code, "message": message})


def make_request(request_id: str, operation: str, params: Mapping[str, Any] | None = None) -> bytes:
    """Test/development helper for generating a canonical request line."""
    payload = {
        "protocol": SIDECAR_PROTOCOL_NAME,
        "version": SIDECAR_PROTOCOL_VERSION,
        "request_id": request_id,
        "operation": operation,
        "params": dict(params or {}),
    }
    return (json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
