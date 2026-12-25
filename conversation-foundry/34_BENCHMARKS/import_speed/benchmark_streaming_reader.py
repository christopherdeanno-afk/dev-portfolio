#!/usr/bin/env python3
"""Development benchmark for bounded-memory top-level JSON array streaming."""

from __future__ import annotations

import argparse
import gc
import json
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PRODUCT_SRC = PROJECT_ROOT / "51_PRODUCT_SOURCE" / "src"
if str(PRODUCT_SRC) not in sys.path:
    sys.path.insert(0, str(PRODUCT_SRC))

from conversation_foundry.streaming_json import iter_top_level_array_objects  # noqa: E402


def _record(index: int, payload_bytes: int) -> dict:
    return {
        "id": f"benchmark-{index}",
        "title": "benchmark",
        "mapping": {
            "node": {
                "id": "node",
                "parent": None,
                "message": {
                    "id": f"message-{index}",
                    "author": {"role": "user"},
                    "content": {
                        "content_type": "text",
                        "parts": ["x" * payload_bytes],
                    },
                },
            }
        },
    }


def _write_source(path: Path, count: int, payload_bytes: int) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("[")
        for index in range(count):
            if index:
                handle.write(",")
            json.dump(_record(index, payload_bytes), handle, separators=(",", ":"))
        handle.write("]")


def measure(count: int, payload_bytes: int) -> dict[str, int | float]:
    with tempfile.TemporaryDirectory() as temporary:
        source = Path(temporary) / "conversations.json"
        _write_source(source, count, payload_bytes)
        size = source.stat().st_size
        gc.collect()
        tracemalloc.start()
        started = time.perf_counter()
        observed = 0
        for record in iter_top_level_array_objects(source):
            observed += 1
            if not record.get("id"):
                raise AssertionError("benchmark record lost required id")
        elapsed = time.perf_counter() - started
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        if observed != count:
            raise AssertionError(f"expected {count} records, observed {observed}")
        return {
            "record_count": count,
            "payload_bytes_per_record": payload_bytes,
            "source_size_bytes": size,
            "elapsed_seconds": elapsed,
            "throughput_mib_per_second": (size / (1024 * 1024)) / elapsed,
            "tracemalloc_peak_bytes": peak,
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--small-count", type=int, default=100)
    parser.add_argument("--large-count", type=int, default=5000)
    parser.add_argument("--payload-bytes", type=int, default=4096)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    small = measure(args.small_count, args.payload_bytes)
    large = measure(args.large_count, args.payload_bytes)
    ratio = large["tracemalloc_peak_bytes"] / max(1, small["tracemalloc_peak_bytes"])
    report = {
        "benchmark": "streaming_json_reader_bounded_memory",
        "measurement_note": "tracemalloc measures traced Python allocations, not total process RSS; results are environment-specific evidence, not a universal guarantee",
        "small": small,
        "large": large,
        "large_to_small_source_size_ratio": large["source_size_bytes"] / small["source_size_bytes"],
        "large_to_small_peak_memory_ratio": ratio,
    }
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
