"""JSON database implementation assigned to expansion bay B."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import tempfile
from typing import Any

from config.settings import PROJECT_ROOT
from core.file_lock import FileLock


SLOT_ID = "module_b"
_MISSING = object()


@dataclass(frozen=True)
class JsonStoreConnection:
    path: Path


class JsonStoreCorruptionError(RuntimeError):
    """Raised when the JSON store cannot be parsed as an object."""


def validate() -> bool:
    return True


def connect(path: Path | None = None) -> JsonStoreConnection:
    target = path or PROJECT_ROOT / ".devplaybook_data" / "store.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    with _exclusive_lock(target):
        if not target.exists():
            _atomic_write_json(target, {})
        else:
            _read_json_object(target)
    return JsonStoreConnection(path=target)


def execute(connection: JsonStoreConnection, key: str, value: Any = _MISSING) -> Any:
    with _exclusive_lock(connection.path):
        data = _read_json_object(connection.path)
        if value is _MISSING:
            return data.get(key)
        data[key] = value
        _atomic_write_json(connection.path, data)
        return value


def disconnect(connection: JsonStoreConnection) -> bool:
    if not connection.path.exists():
        raise RuntimeError(f"database file disappeared: {connection.path}")
    return True


class _exclusive_lock:
    def __init__(self, target_path: Path) -> None:
        self.lock_path = target_path.with_suffix(target_path.suffix + ".lock")
        self.lock: FileLock | None = None

    def __enter__(self) -> None:
        self.lock = FileLock(self.lock_path)
        self.lock.__enter__()

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        if self.lock is None:
            return
        self.lock.__exit__(exc_type, exc, tb)
        self.lock = None


def _read_json_object(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise JsonStoreCorruptionError(f"JSON store is corrupted: {path}") from exc
    if not isinstance(data, dict):
        raise JsonStoreCorruptionError(f"JSON store root must be an object: {path}")
    return data


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    raw = json.dumps(data, indent=2, sort_keys=True).encode("utf-8")
    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.atomic_tmp_",
        suffix=".json",
        dir=path.parent,
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        if _read_json_object(temp_path) != data:
            raise RuntimeError("temporary JSON store verification failed")
        os.replace(temp_path, path)
        _fsync_directory(path.parent)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def _fsync_directory(directory: Path) -> None:
    if not hasattr(os, "O_DIRECTORY"):
        return
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
