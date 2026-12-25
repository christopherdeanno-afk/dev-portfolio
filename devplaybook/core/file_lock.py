"""Cross-platform advisory file locking used by durable local writes."""

from __future__ import annotations

import os
from pathlib import Path
from typing import BinaryIO

try:
    import fcntl
except ImportError:  # pragma: no cover - exercised on Windows
    fcntl = None  # type: ignore[assignment]

try:
    import msvcrt
except ImportError:  # pragma: no cover - exercised on POSIX
    msvcrt = None  # type: ignore[assignment]


class FileLockError(RuntimeError):
    """Raised when the platform cannot provide the required file lock."""


class FileLockUnavailable(FileLockError):
    """Raised when a non-blocking lock is already held."""


class FileLock:
    """Lock one byte in a dedicated lock file on POSIX or Windows."""

    def __init__(self, path: Path, *, blocking: bool = True) -> None:
        self.path = path
        self.blocking = blocking
        self._handle: BinaryIO | None = None

    def __enter__(self) -> "FileLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle = self.path.open("a+b")
        self._handle = handle
        try:
            self._acquire(handle)
        except Exception:
            handle.close()
            self._handle = None
            raise
        return self

    def __exit__(self, _exc_type: object, _exc: object, _tb: object) -> None:
        if self._handle is None:
            return
        try:
            self._release(self._handle)
        finally:
            self._handle.close()
            self._handle = None

    def _acquire(self, handle: BinaryIO) -> None:
        if fcntl is not None:
            operation = fcntl.LOCK_EX
            if not self.blocking:
                operation |= fcntl.LOCK_NB
            try:
                fcntl.flock(handle.fileno(), operation)
            except BlockingIOError as exc:
                raise FileLockUnavailable(f"file lock is already held: {self.path}") from exc
            return

        if msvcrt is not None:  # pragma: no cover - exercised on Windows
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\0")
                handle.flush()
            handle.seek(0)
            mode = msvcrt.LK_LOCK if self.blocking else msvcrt.LK_NBLCK
            try:
                msvcrt.locking(handle.fileno(), mode, 1)
            except OSError as exc:
                raise FileLockUnavailable(f"file lock is already held: {self.path}") from exc
            return

        raise FileLockError("this platform provides neither fcntl nor msvcrt file locking")

    def _release(self, handle: BinaryIO) -> None:
        if fcntl is not None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            return
        if msvcrt is not None:  # pragma: no cover - exercised on Windows
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            return
        raise FileLockError("this platform provides neither fcntl nor msvcrt file locking")


def validate() -> bool:
    if fcntl is None and msvcrt is None:
        raise FileLockError("no supported file-lock backend is available")
    return True
