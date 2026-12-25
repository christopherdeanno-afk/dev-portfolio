#!/usr/bin/env python3
"""Lightweight React development host for Conversation Foundry.

Private development infrastructure only. It lets the canonical React GUI run in
constrained workspaces without compiling Tauri/Rust or freezing the Python
sidecar. The host is loopback-only, compiles the dependency-free TypeScript
slice into a temporary directory, and bridges requests directly to the same
allowlisted DesktopOperationDispatcher used by the production sidecar.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import json
import mimetypes
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[3]
PRODUCT_SRC = PROJECT_ROOT / "51_PRODUCT_SOURCE" / "src"
REACT_FRONTEND = PROJECT_ROOT / "20_DESKTOP_APPLICATION" / "runtime_shell" / "react_frontend"
DEVELOPMENT_HOST = Path(__file__).resolve().parent
MAX_REQUEST_BYTES = 1_048_576
if str(PRODUCT_SRC) not in sys.path:
    sys.path.insert(0, str(PRODUCT_SRC))
from conversation_foundry.desktop_api import DesktopAPIError, DesktopOperationDispatcher  # noqa: E402

@dataclass(frozen=True)
class DevelopmentHostConfig:
    compiled_root: Path
    react_umd: Path
    react_dom_umd: Path
    open_files: tuple[str, ...] = ()
    open_folder: str | None = None
    save_path: str | None = None
    drop_paths: tuple[str, ...] = ()

@dataclass
class DevelopmentHostState:
    dispatcher: DesktopOperationDispatcher = field(default_factory=DesktopOperationDispatcher)
    events: list[dict[str, Any]] = field(default_factory=list)
    actions: list[dict[str, str]] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)
    def enqueue_drop(self, paths: tuple[str, ...]) -> dict[str, Any]:
        with self.lock:
            event = {"sequence": len(self.events) + 1, "type": "drop", "paths": list(paths)}
            self.events.append(event)
            return event
    def events_after(self, cursor: int) -> tuple[int, list[dict[str, Any]]]:
        with self.lock:
            return len(self.events), [e for e in self.events if int(e["sequence"]) > cursor]
    def record_action(self, action: str, path: str) -> None:
        with self.lock:
            self.actions.append({"action": action, "path": path})

def _json_bytes(payload: Any) -> bytes:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")

def _safe_static_path(root: Path, requested: str) -> Path | None:
    candidate = (root / requested.lstrip("/")).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return None
    return candidate

def _handler_factory(config: DevelopmentHostConfig, state: DevelopmentHostState):
    class Handler(BaseHTTPRequestHandler):
        server_version = "ConversationFoundryDevHost/1"
        def log_message(self, fmt: str, *args: object) -> None:
            print(f"[dev-host] {self.address_string()} {fmt % args}", file=sys.stderr, flush=True)
        def _send_bytes(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status); self.send_header("content-type", content_type); self.send_header("content-length", str(len(body))); self.send_header("cache-control", "no-store"); self.end_headers(); self.wfile.write(body)
        def _send_json(self, status: int, payload: Any) -> None:
            self._send_bytes(status, _json_bytes(payload), "application/json; charset=utf-8")
        def _ok(self, result: Any) -> None:
            self._send_json(HTTPStatus.OK, {"ok": True, "result": result})
        def _error(self, status: int, code: str, message: str) -> None:
            self._send_json(status, {"ok": False, "error": {"code": code, "message": message}})
        def _read_json_body(self) -> dict[str, Any] | None:
            try: length = int(self.headers.get("content-length", "0"))
            except ValueError:
                self._error(HTTPStatus.BAD_REQUEST, "invalid_content_length", "content-length must be an integer"); return None
            if length < 0 or length > MAX_REQUEST_BYTES:
                self._error(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "request_too_large", f"request exceeds {MAX_REQUEST_BYTES} bytes"); return None
            try: payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._error(HTTPStatus.BAD_REQUEST, "invalid_json", "request body must be one UTF-8 JSON object"); return None
            if not isinstance(payload, dict):
                self._error(HTTPStatus.BAD_REQUEST, "invalid_json", "request body must be a JSON object"); return None
            return payload
        def _serve_file(self, path: Path) -> None:
            if not path.is_file(): self._error(HTTPStatus.NOT_FOUND, "not_found", "resource not found"); return
            content_type, _ = mimetypes.guess_type(path.name)
            self._send_bytes(HTTPStatus.OK, path.read_bytes(), content_type or "application/octet-stream")
        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path); path = parsed.path
            if path in {"/", "/index.html"}: return self._serve_file(DEVELOPMENT_HOST / "dev_index.html")
            if path == "/style.css": return self._serve_file(DEVELOPMENT_HOST / "style.css")
            if path == "/__vendor__/react.js": return self._serve_file(config.react_umd)
            if path == "/__vendor__/react-dom.js": return self._serve_file(config.react_dom_umd)
            if path.startswith("/app/"):
                candidate = _safe_static_path(config.compiled_root, path.removeprefix("/app/"))
                return self._error(HTTPStatus.BAD_REQUEST, "invalid_path", "invalid static path") if candidate is None else self._serve_file(candidate)
            if path == "/__foundry_dev__/native/open-files": return self._ok(list(config.open_files))
            if path == "/__foundry_dev__/native/open-folder": return self._ok(config.open_folder)
            if path == "/__foundry_dev__/native/save-path": return self._ok(config.save_path)
            if path == "/__foundry_dev__/events":
                try: cursor = max(0, int(parse_qs(parsed.query).get("after", ["0"])[0]))
                except ValueError: return self._error(HTTPStatus.BAD_REQUEST, "invalid_cursor", "after must be an integer")
                current, events = state.events_after(cursor); return self._ok({"cursor": current, "events": events})
            if path == "/__foundry_dev__/actions":
                with state.lock: actions = list(state.actions)
                return self._ok(actions)
            if path == "/__foundry_dev__/status":
                return self._ok({"host": "development", "production_tauri_replaced": False, "loopback_only_default": True, "configured_open_file_count": len(config.open_files), "configured_drop_path_count": len(config.drop_paths)})
            return self._error(HTTPStatus.NOT_FOUND, "not_found", "resource not found")
        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            if path == "/__foundry_dev__/engine":
                payload = self._read_json_body()
                if payload is None: return
                operation, params = payload.get("operation"), payload.get("params", {})
                if not isinstance(operation, str) or not operation: return self._error(HTTPStatus.BAD_REQUEST, "invalid_operation", "operation must be a non-empty string")
                if not isinstance(params, dict): return self._error(HTTPStatus.BAD_REQUEST, "invalid_params", "params must be a JSON object")
                try: result = state.dispatcher.dispatch(operation, params)
                except DesktopAPIError as exc: return self._error(HTTPStatus.BAD_REQUEST, exc.code, exc.message)
                except Exception as exc:
                    print(f"[dev-host] engine error: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
                    return self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "internal_error", "engine operation failed")
                return self._ok(result)
            if path == "/__foundry_dev__/simulate-drop": return self._ok(state.enqueue_drop(config.drop_paths))
            if path in {"/__foundry_dev__/native/reveal", "/__foundry_dev__/native/open-default"}:
                payload = self._read_json_body()
                if payload is None: return
                value = payload.get("path")
                if not isinstance(value, str) or not value: return self._error(HTTPStatus.BAD_REQUEST, "invalid_path", "path must be a non-empty string")
                action = "reveal" if path.endswith("/reveal") else "open-default"; state.record_action(action, value); return self._ok({"recorded": True, "action": action, "path": value})
            return self._error(HTTPStatus.NOT_FOUND, "not_found", "resource not found")
    return Handler

def create_server(config: DevelopmentHostConfig, *, host: str = "127.0.0.1", port: int = 0, state: DevelopmentHostState | None = None) -> ThreadingHTTPServer:
    if host not in {"127.0.0.1", "localhost", "::1"}: raise ValueError("development host is loopback-only; use a loopback host")
    for required in (config.compiled_root, config.react_umd, config.react_dom_umd):
        if not required.exists(): raise FileNotFoundError(required)
    server = ThreadingHTTPServer((host, port), _handler_factory(config, state or DevelopmentHostState())); server.daemon_threads = True; return server

def compile_frontend(output_dir: Path, *, tsc: str | None = None) -> Path:
    compiler = tsc or shutil.which("tsc")
    if not compiler: raise RuntimeError("TypeScript compiler 'tsc' is required for the lightweight development host")
    output_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([compiler, "--project", str(REACT_FRONTEND / "dev_tsconfig.json"), "--outDir", str(output_dir)], cwd=PROJECT_ROOT, check=True)
    return output_dir

def _default_vendor_candidates() -> tuple[Path | None, Path | None]:
    bases = [Path("/opt/pyvenv/lib/python3.13/site-packages/nbclassic/static/components"), Path("/opt/pyvenv/lib64/python3.13/site-packages/nbclassic/static/components")]
    for base in bases:
        react_candidates = [base / "react" / "react.production.min.js", base / "react" / "umd" / "react.production.min.js"]
        dom_candidates = [base / "react-dom" / "react-dom.production.min.js", base / "react-dom" / "umd" / "react-dom.production.min.js", base / "react" / "react-dom.production.min.js"]
        react = next((p for p in react_candidates if p.is_file()), None); dom = next((p for p in dom_candidates if p.is_file()), None)
        if react is not None and dom is not None: return react, dom
    return None, None

def _parser() -> argparse.ArgumentParser:
    react, dom = _default_vendor_candidates(); p = argparse.ArgumentParser(description="Run the lightweight Conversation Foundry React development host")
    p.add_argument("--host", default="127.0.0.1"); p.add_argument("--port", type=int, default=0); p.add_argument("--react-umd", type=Path, default=react); p.add_argument("--react-dom-umd", type=Path, default=dom)
    p.add_argument("--open-file", action="append", default=[]); p.add_argument("--open-folder", default=None); p.add_argument("--save-path", default=None); p.add_argument("--drop-path", action="append", default=[]); return p

def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.react_umd is None or args.react_dom_umd is None: _parser().error("React UMD paths are required; provide --react-umd and --react-dom-umd")
    with tempfile.TemporaryDirectory(prefix="conversation_foundry_gui_dev_") as temp_dir:
        compiled = compile_frontend(Path(temp_dir) / "compiled")
        config = DevelopmentHostConfig(compiled, args.react_umd, args.react_dom_umd, tuple(args.open_file), args.open_folder, args.save_path, tuple(args.drop_path))
        server = create_server(config, host=args.host, port=args.port); address, port = server.server_address[:2]
        print(f"Conversation Foundry development GUI: http://{address}:{port}/", flush=True); print("Lightweight development/test host; production Tauri is not running.", flush=True)
        try: server.serve_forever(poll_interval=0.2)
        except KeyboardInterrupt: pass
        finally: server.server_close()
    return 0
if __name__ == "__main__": raise SystemExit(main())
