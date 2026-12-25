from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

from expansion.bays.module_b import (
    JsonStoreCorruptionError,
    connect,
    disconnect,
    execute,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_json_store_atomic_write_and_read(tmp_path: Path) -> None:
    store = tmp_path / "store.json"
    connection = connect(store)

    assert execute(connection, "answer", 42) == 42
    assert execute(connection, "answer") == 42
    assert disconnect(connection) is True
    assert json.loads(store.read_text(encoding="utf-8")) == {"answer": 42}


def test_json_store_can_persist_json_null(tmp_path: Path) -> None:
    store = tmp_path / "store.json"
    connection = connect(store)

    assert execute(connection, "nullable", None) is None
    assert execute(connection, "nullable") is None
    assert json.loads(store.read_text(encoding="utf-8")) == {"nullable": None}


def test_json_store_corruption_fails_loudly(tmp_path: Path) -> None:
    store = tmp_path / "store.json"
    store.write_text("{not-json", encoding="utf-8")

    with pytest.raises(JsonStoreCorruptionError):
        connect(store)


def test_json_store_concurrent_writers_preserve_updates(tmp_path: Path) -> None:
    store = tmp_path / "store.json"
    connect(store)
    code = """
import sys
from pathlib import Path
from expansion.bays.module_b import connect, execute
connection = connect(Path(sys.argv[1]))
execute(connection, sys.argv[2], sys.argv[3])
"""
    processes = [
        subprocess.Popen(
            [sys.executable, "-c", code, str(store), f"k{index}", f"v{index}"],
            cwd=PROJECT_ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        for index in range(8)
    ]
    for process in processes:
        stdout, stderr = process.communicate(timeout=10)
        assert process.returncode == 0, stdout + stderr

    data = json.loads(store.read_text(encoding="utf-8"))
    assert data == {f"k{index}": f"v{index}" for index in range(8)}
