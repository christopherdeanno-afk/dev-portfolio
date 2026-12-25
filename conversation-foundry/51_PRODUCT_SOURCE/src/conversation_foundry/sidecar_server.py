"""Conversation Foundry desktop sidecar process.

Transport is newline-delimited JSON over stdin/stdout.  stdout is reserved for
protocol frames; diagnostics go to stderr.  No TCP/HTTP listener is created.
"""

from __future__ import annotations

import argparse
import sys
from typing import BinaryIO

from .desktop_api import DesktopAPIError, DesktopOperationDispatcher
from .sidecar_protocol import (
    SidecarProtocolError,
    encode_response,
    error_response,
    parse_request_line,
    success_response,
)


def handle_line(line: bytes, dispatcher: DesktopOperationDispatcher | None = None) -> bytes:
    dispatcher = dispatcher or DesktopOperationDispatcher()
    request_id = "protocol-error"
    try:
        request = parse_request_line(line)
        request_id = request.request_id
        result = dispatcher.dispatch(request.operation, request.params)
        response = success_response(request.request_id, result)
    except SidecarProtocolError as exc:
        response = error_response(request_id, exc.code, exc.message)
    except DesktopAPIError as exc:
        response = error_response(request_id, exc.code, exc.message)
    except Exception as exc:  # final protocol boundary: never emit traceback on stdout
        print(f"sidecar internal error: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        response = error_response(request_id, "internal_error", "operation failed inside the sidecar")
    return encode_response(response)


def run_stdio(stdin: BinaryIO, stdout: BinaryIO) -> int:
    dispatcher = DesktopOperationDispatcher()
    for line in stdin:
        if not line.strip():
            continue
        stdout.write(handle_line(line, dispatcher))
        stdout.flush()
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="conversation-foundry-sidecar")
    parser.add_argument("--stdio", action="store_true", help="serve the desktop JSON-lines protocol on stdin/stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if not args.stdio:
        _build_parser().error("--stdio is required")
    return run_stdio(sys.stdin.buffer, sys.stdout.buffer)


if __name__ == "__main__":
    raise SystemExit(main())
