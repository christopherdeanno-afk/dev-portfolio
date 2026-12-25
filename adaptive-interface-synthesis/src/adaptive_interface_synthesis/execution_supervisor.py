"""Shared bounded execution supervision for PASS 07 factory and customer runtimes.

This module intentionally uses only the Python standard library so the exact source can
be copied into generated customer wrappers. It is process supervision, not a security
sandbox. The supported claim is trusted local programs on Linux/POSIX.
"""

from __future__ import annotations

import codecs
import hashlib
import json
import os
import queue
import signal
import subprocess
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Iterable


@dataclass(frozen=True)
class ExecutionPolicy:
    timeout_seconds: float = 300.0
    terminate_grace_seconds: float = 0.75
    max_stdout_bytes: int = 1_048_576
    max_stderr_bytes: int = 1_048_576
    read_chunk_bytes: int = 4096
    history_limit: int = 100

    def validate(self) -> None:
        if self.timeout_seconds <= 0 or self.timeout_seconds > 86_400:
            raise ValueError("timeout_seconds must be greater than zero and no more than one day")
        if self.terminate_grace_seconds < 0 or self.terminate_grace_seconds > 60:
            raise ValueError("terminate_grace_seconds must be between zero and 60")
        for name, value in (("max_stdout_bytes", self.max_stdout_bytes), ("max_stderr_bytes", self.max_stderr_bytes)):
            if value < 1024 or value > 256 * 1024 * 1024:
                raise ValueError(f"{name} must be between 1 KiB and 256 MiB")
        if self.read_chunk_bytes < 256 or self.read_chunk_bytes > 1024 * 1024:
            raise ValueError("read_chunk_bytes must be between 256 bytes and 1 MiB")
        if self.history_limit < 1 or self.history_limit > 10_000:
            raise ValueError("history_limit must be between 1 and 10000")


@dataclass(frozen=True)
class StreamSummary:
    captured_text: str
    captured_bytes: int
    observed_bytes: int
    truncated: bool
    line_count: int
    sha256: str


class _BoundedCapture:
    def __init__(self, maximum: int) -> None:
        self.maximum = maximum
        self._captured = bytearray()
        self.observed = 0
        self.lines = 0
        self.digest = hashlib.sha256()

    def add(self, data: bytes) -> None:
        self.observed += len(data)
        self.lines += data.count(b"\n")
        self.digest.update(data)
        remaining = self.maximum - len(self._captured)
        if remaining > 0:
            self._captured.extend(data[:remaining])

    def summary(self) -> StreamSummary:
        text = bytes(self._captured).decode("utf-8", errors="replace")
        return StreamSummary(
            captured_text=text,
            captured_bytes=len(self._captured),
            observed_bytes=self.observed,
            truncated=self.observed > len(self._captured),
            line_count=self.lines + (1 if self.observed and not text.endswith("\n") else 0),
            sha256=self.digest.hexdigest(),
        )


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def snapshot_workspace(root: Path, *, ignored_top_level: Iterable[str] = (".ais_runtime",)) -> dict[str, dict[str, Any]]:
    """Return a stable file-only snapshot for output and side-effect comparison."""
    ignored = set(ignored_top_level)
    result: dict[str, dict[str, Any]] = {}
    if not root.exists():
        return result
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if relative.parts and relative.parts[0] in ignored:
            continue
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            stat = path.stat()
            result[relative.as_posix()] = {
                "size": stat.st_size,
                "sha256": _sha256_file(path),
                "mode": stat.st_mode & 0o777,
            }
    return result


def compare_snapshots(before: dict[str, Any], after: dict[str, Any]) -> dict[str, list[str]]:
    return {
        "created": sorted(set(after) - set(before)),
        "modified": sorted(key for key in set(before) & set(after) if before[key] != after[key]),
        "deleted": sorted(set(before) - set(after)),
    }


class ExecutionSession:
    """One asynchronously observable subprocess execution with bounded captures."""

    def __init__(
        self,
        argv: list[str],
        *,
        cwd: Path,
        env: dict[str, str],
        policy: ExecutionPolicy | None = None,
        workspace_root: Path | None = None,
    ) -> None:
        if not argv or not all(isinstance(item, str) and item for item in argv):
            raise ValueError("argv must be a nonempty list of nonempty strings")
        self.argv = list(argv)
        self.cwd = cwd.resolve()
        self.env = dict(env)
        self.policy = policy or ExecutionPolicy()
        self.policy.validate()
        self.workspace_root = workspace_root.resolve() if workspace_root is not None else self.cwd
        self.process: subprocess.Popen[bytes] | None = None
        self.events: queue.Queue[dict[str, Any]] = queue.Queue()
        self._captures = {
            "stdout": _BoundedCapture(self.policy.max_stdout_bytes),
            "stderr": _BoundedCapture(self.policy.max_stderr_bytes),
        }
        self._reader_threads: list[threading.Thread] = []
        self._started_monotonic: float | None = None
        self._completed_monotonic: float | None = None
        self._before: dict[str, Any] = {}
        self._termination = {
            "scope": "posix_process_group" if os.name == "posix" else "single_process",
            "reason": "natural_exit",
            "terminate_sent": False,
            "kill_sent": False,
        }
        self._final_result: dict[str, Any] | None = None
        self._cancel_deadline: float | None = None
        self._lock = threading.Lock()

    def start(self) -> "ExecutionSession":
        if self.process is not None:
            raise RuntimeError("execution session has already started")
        self.cwd.mkdir(parents=True, exist_ok=True)
        self.workspace_root.mkdir(parents=True, exist_ok=True)
        self._before = snapshot_workspace(self.workspace_root)
        self._started_monotonic = time.monotonic()
        self.process = subprocess.Popen(
            self.argv,
            cwd=self.cwd,
            env=self.env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
            start_new_session=os.name == "posix",
        )
        self.events.put({"kind": "started", "pid": self.process.pid, "argv": list(self.argv)})
        assert self.process.stdout is not None and self.process.stderr is not None
        for name, stream in (("stdout", self.process.stdout), ("stderr", self.process.stderr)):
            thread = threading.Thread(target=self._read_stream, args=(name, stream), daemon=True)
            thread.start()
            self._reader_threads.append(thread)
        return self

    def _read_stream(self, name: str, stream: Any) -> None:
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        while True:
            reader = getattr(stream, "read1", stream.read)
            data = reader(self.policy.read_chunk_bytes)
            if not data:
                tail = decoder.decode(b"", final=True)
                if tail:
                    self.events.put({"kind": "stream", "stream": name, "text": tail})
                break
            capture = self._captures[name]
            capture.add(data)
            text = decoder.decode(data, final=False)
            if text:
                self.events.put({"kind": "stream", "stream": name, "text": text})
        self.events.put({"kind": "stream_closed", "stream": name})

    def poll_events(self) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        while True:
            try:
                records.append(self.events.get_nowait())
            except queue.Empty:
                return records

    def _signal(self, sig: signal.Signals) -> bool:
        process = self.process
        if process is None or process.poll() is not None:
            return False
        try:
            if os.name == "posix":
                os.killpg(process.pid, sig)
            elif sig == signal.SIGTERM:
                process.terminate()
            else:
                process.kill()
            return True
        except ProcessLookupError:
            return False

    def cancel(self, reason: str = "user_cancelled") -> bool:
        sent = self._signal(signal.SIGTERM)
        if sent:
            self._termination["reason"] = reason
            self._termination["terminate_sent"] = True
            self._cancel_deadline = time.monotonic() + self.policy.terminate_grace_seconds
            self.events.put({"kind": "termination", "signal": "SIGTERM", "reason": reason})
        return sent

    def _force_kill_if_needed(self) -> None:
        process = self.process
        if process is None or process.poll() is not None:
            return
        if self._signal(signal.SIGKILL):
            self._termination["kill_sent"] = True
            self.events.put({"kind": "termination", "signal": "SIGKILL", "reason": self._termination["reason"]})

    def wait(self, on_event: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
        if self.process is None:
            self.start()
        assert self.process is not None and self._started_monotonic is not None
        deadline = self._started_monotonic + self.policy.timeout_seconds
        while self.process.poll() is None:
            for event in self.poll_events():
                if on_event is not None:
                    on_event(event)
            if self._termination["reason"] == "user_cancelled" and self._cancel_deadline is not None and time.monotonic() >= self._cancel_deadline:
                self._force_kill_if_needed()
                self._cancel_deadline = None
            if time.monotonic() >= deadline:
                self._termination["reason"] = "timeout"
                if self._signal(signal.SIGTERM):
                    self._termination["terminate_sent"] = True
                    self.events.put({"kind": "termination", "signal": "SIGTERM", "reason": "timeout"})
                grace_deadline = time.monotonic() + self.policy.terminate_grace_seconds
                while self.process.poll() is None and time.monotonic() < grace_deadline:
                    time.sleep(0.02)
                self._force_kill_if_needed()
                break
            time.sleep(0.02)
        self.process.wait()
        for thread in self._reader_threads:
            thread.join(timeout=2)
        if self.process.stdout is not None:
            self.process.stdout.close()
        if self.process.stderr is not None:
            self.process.stderr.close()
        for event in self.poll_events():
            if on_event is not None:
                on_event(event)
        self._completed_monotonic = time.monotonic()
        return self.result()

    def result(self) -> dict[str, Any]:
        with self._lock:
            if self._final_result is not None:
                return dict(self._final_result)
            if self.process is None or self.process.poll() is None or self._started_monotonic is None:
                raise RuntimeError("execution is not complete")
            completed = self._completed_monotonic or time.monotonic()
            after = snapshot_workspace(self.workspace_root)
            stdout = self._captures["stdout"].summary()
            stderr = self._captures["stderr"].summary()
            self._final_result = {
                "schema_version": 1,
                "argv": list(self.argv),
                "returncode": int(self.process.returncode or 0),
                "timed_out": self._termination["reason"] == "timeout",
                "cancelled": self._termination["reason"] == "user_cancelled",
                "duration_seconds": round(completed - self._started_monotonic, 6),
                "termination": dict(self._termination),
                "stdout": stdout.captured_text,
                "stderr": stderr.captured_text,
                "streams": {
                    "stdout": asdict(stdout),
                    "stderr": asdict(stderr),
                },
                "workspace_changes": compare_snapshots(self._before, after),
                "execution_boundary": {
                    "shell": False,
                    "stdin": "DEVNULL",
                    "sandbox": False,
                    "trusted_target_required": True,
                },
            }
            self.events.put({"kind": "completed", "result": dict(self._final_result)})
            return dict(self._final_result)


def run_supervised(
    argv: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    policy: ExecutionPolicy | None = None,
    workspace_root: Path | None = None,
    on_event: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    return ExecutionSession(argv, cwd=cwd, env=env, policy=policy, workspace_root=workspace_root).start().wait(on_event=on_event)


def append_execution_history(path: Path, record: dict[str, Any], *, limit: int = 100) -> None:
    """Atomically retain a bounded local execution history outside the target workspace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    if path.is_file():
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, list):
                rows = [item for item in payload if isinstance(item, dict)]
        except (OSError, json.JSONDecodeError):
            rows = []
    rows.append(record)
    rows = rows[-max(1, limit):]
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(rows, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temp, path)
