"""Small internal benchmark recorder for PASS 07 wrapper synthesis."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .util import write_json


@dataclass
class BenchmarkRecorder:
    started: float = field(default_factory=time.perf_counter)
    phases: dict[str, float] = field(default_factory=dict)
    _phase_started: dict[str, float] = field(default_factory=dict)

    def begin(self, name: str) -> None:
        self._phase_started[name] = time.perf_counter()

    def end(self, name: str) -> None:
        started = self._phase_started.pop(name, None)
        if started is None:
            raise ValueError(f"benchmark phase was not started: {name}")
        self.phases[name] = round(time.perf_counter() - started, 6)

    def report(
        self,
        *,
        source_file_count: int,
        operation_count: int,
        package_root: Path,
        probe_report: dict[str, Any] | None,
    ) -> dict[str, Any]:
        files = [path for path in package_root.rglob("*") if path.is_file()]
        return {
            "schema_version": 1,
            "pass_id": "PASS_07_OPERATIONAL_HARDENING",
            "status": "PASS",
            "total_seconds": round(time.perf_counter() - self.started, 6),
            "phase_seconds": dict(sorted(self.phases.items())),
            "source_file_count": source_file_count,
            "operation_count": operation_count,
            "package_file_count": len(files),
            "package_uncompressed_bytes": sum(path.stat().st_size for path in files),
            "probe_summary": (probe_report or {}).get("summary", {}),
            "truth": "Internal performance observation for this host and retained job; not a product speed guarantee.",
        }


def write_benchmark(path: Path, report: dict[str, Any]) -> None:
    write_json(path, report)
