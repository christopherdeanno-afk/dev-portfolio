#!/usr/bin/env python3
"""Full Russian Doll V4 relocation/tamper regression with observable timings.

This harness intentionally does not modify the Russian Doll V4 engine. By default it
runs the complete relocation/tamper regression. ``--fast`` is a read-only preflight
and must never be represented as the full regression.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from collections import OrderedDict
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
GENERATED_TAMPER_FILES = (
    "START_HERE.md",
    "FILE_TREE.md",
    "FILE_TREE.txt",
    "PROPAGATION_MANIFEST.md",
)
GENERATED_MISMATCH_MESSAGES = (
    "START_HERE.md differs from canonical generated content",
    "FILE_TREE.md differs from canonical generated content",
    "FILE_TREE.txt differs from canonical generated content",
    "PROPAGATION_MANIFEST.md differs from canonical generated content",
)
FULL_PHASES = 10


class Reporter:
    def __init__(self, heartbeat_seconds: float) -> None:
        self.started = time.monotonic()
        self.heartbeat_seconds = heartbeat_seconds
        self.timings: "OrderedDict[str, float]" = OrderedDict()

    def stamp(self) -> str:
        elapsed = max(0.0, time.monotonic() - self.started)
        minutes, seconds = divmod(elapsed, 60.0)
        hours, minutes = divmod(int(minutes), 60)
        return f"[{hours:02d}:{minutes:02d}:{seconds:06.3f}]"

    def phase_start(self, number: int, total: int, label: str) -> float:
        print(f"{self.stamp()} [{number}/{total}] {label}...", flush=True)
        return time.monotonic()

    def phase_end(self, label: str, phase_started: float) -> float:
        elapsed = time.monotonic() - phase_started
        self.timings[label] = elapsed
        print(f"{self.stamp()}     completed in {elapsed:.3f}s", flush=True)
        return elapsed

    def heartbeat(self, label: str, command_started: float) -> None:
        elapsed = time.monotonic() - command_started
        print(
            f"{self.stamp()}     heartbeat: {label} still running ({elapsed:.1f}s)",
            flush=True,
        )


def load_config(root: Path) -> dict:
    return json.loads((root / "russian_doll_config.json").read_text(encoding="utf-8"))


def run_russian_doll(
    root: Path,
    reporter: Reporter,
    phase_label: str,
    *args: str,
    expected: int = 0,
) -> str:
    command = [sys.executable, str(root / "tools" / "russian_doll.py"), *args]
    process = subprocess.Popen(
        command,
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    command_started = time.monotonic()
    heartbeat = reporter.heartbeat_seconds

    while True:
        try:
            stdout, stderr = process.communicate(timeout=heartbeat)
            break
        except subprocess.TimeoutExpired:
            reporter.heartbeat(phase_label, command_started)

    combined = stdout + ("\n" + stderr if stderr else "")
    if process.returncode != expected:
        raise AssertionError(
            f"Expected exit {expected}, got {process.returncode}: {' '.join(args)}\n"
            f"--- stdout ---\n{stdout}\n--- stderr ---\n{stderr}"
        )
    return combined


def assert_contains_all(output: str, fragments: Iterable[str], context: str) -> None:
    missing = [fragment for fragment in fragments if fragment not in output]
    if missing:
        raise AssertionError(
            f"{context} did not report every required condition. Missing: {missing!r}\n"
            f"--- verifier output ---\n{output}"
        )


def print_report(title: str, reporter: Reporter) -> None:
    print()
    print(title)
    print("-" * len(title))
    for label, elapsed in reporter.timings.items():
        print(f"{label + ':':38s} {elapsed:9.3f}s")
    print(f"{'TOTAL:':38s} {time.monotonic() - reporter.started:9.3f}s")


def run_fast(reporter: Reporter) -> int:
    phase = reporter.phase_start(1, 1, "Running read-only full-workspace verify preflight")
    run_russian_doll(ROOT, reporter, "Fast verify preflight", "verify")
    reporter.phase_end("Read-only full-workspace verify", phase)
    print_report("Fast Navigation Regression Preflight", reporter)
    print("FAST NAVIGATION REGRESSION: PASS")
    print("FULL NAVIGATION REGRESSION: NOT RUN")
    return 0


def run_full(reporter: Reporter) -> int:
    source_config = load_config(ROOT)
    root_label = source_config["tree"]["root_label"]
    ignore_names = tuple(source_config["tree"].get("ignore_names", []))
    required_root_terms = tuple(
        source_config.get("navigation", {}).get("required_root_purpose_terms", [])
    )

    temporary_root: Path | None = None
    relocated: Path | None = None
    completed = False

    try:
        phase = reporter.phase_start(1, FULL_PHASES, "Creating temporary relocation workspace")
        temporary_root = Path(tempfile.mkdtemp(prefix="conversation-foundry-v4-regression-"))
        reporter.phase_end("Temporary workspace creation", phase)

        phase = reporter.phase_start(2, FULL_PHASES, "Copying workspace once to relocated root")
        relocated = temporary_root / "incidental_extraction_name"
        ignore = shutil.ignore_patterns(*ignore_names) if ignore_names else None
        shutil.copytree(ROOT, relocated, ignore=ignore)
        reporter.phase_end("Workspace copy", phase)

        phase = reporter.phase_start(3, FULL_PHASES, "Refreshing relocated baseline once")
        run_russian_doll(relocated, reporter, "Relocated baseline refresh", "refresh")
        reporter.phase_end("Relocated baseline refresh", phase)

        phase = reporter.phase_start(4, FULL_PHASES, "Verifying relocated baseline once")
        run_russian_doll(relocated, reporter, "Relocated baseline verify", "verify")
        reporter.phase_end("Relocated baseline verify", phase)

        phase = reporter.phase_start(5, FULL_PHASES, "Checking configured root label after relocation")
        start_here = relocated / "START_HERE.md"
        if f"{root_label}/" not in start_here.read_text(encoding="utf-8"):
            raise AssertionError("Configured root label was not preserved on relocation.")
        reporter.phase_end("Relocation root-label check", phase)

        phase = reporter.phase_start(6, FULL_PHASES, "Testing navigation-contract tamper detection")
        config_path = relocated / "russian_doll_config.json"
        original_config_bytes = config_path.read_bytes()
        try:
            altered = json.loads(original_config_bytes.decode("utf-8"))
            altered["managed_folders"][0]["purpose"] = "No matching navigation terms."
            config_path.write_text(json.dumps(altered, indent=2) + "\n", encoding="utf-8")
            output = run_russian_doll(
                relocated,
                reporter,
                "Navigation-contract tamper verify",
                "verify",
                expected=1,
            )
            if required_root_terms:
                expected_contract_messages = tuple(
                    f"russian_doll_config.json root purpose lacks required term: {term!r}"
                    for term in required_root_terms
                )
                assert_contains_all(
                    output,
                    expected_contract_messages,
                    "Navigation-contract tamper",
                )
            elif "Navigation contract issues: 0" in output:
                raise AssertionError("Root-purpose/configuration tamper was not detected.")
        finally:
            config_path.write_bytes(original_config_bytes)
        reporter.phase_end("Navigation-contract tamper detection", phase)

        generated_paths = tuple(relocated / name for name in GENERATED_TAMPER_FILES)
        original_generated = {path: path.read_bytes() for path in generated_paths}
        repair_completed = False
        try:
            phase = reporter.phase_start(7, FULL_PHASES, "Testing all generated-artifact tampers together")
            for path in generated_paths:
                path.write_bytes(
                    original_generated[path]
                    + f"\nPASS_09_5_NAVIGATION_TAMPER::{path.name}\n".encode("utf-8")
                )
            output = run_russian_doll(
                relocated,
                reporter,
                "Generated-artifact tamper verify",
                "verify",
                expected=1,
            )
            assert_contains_all(
                output,
                GENERATED_MISMATCH_MESSAGES,
                "Generated-artifact tamper",
            )
            reporter.phase_end("Generated-artifact tamper detection", phase)

            phase = reporter.phase_start(8, FULL_PHASES, "Repairing all generated artifacts with one refresh")
            run_russian_doll(relocated, reporter, "Refresh repair", "refresh")
            repair_completed = True
            reporter.phase_end("Refresh repair", phase)
        finally:
            if not repair_completed:
                for path, content in original_generated.items():
                    path.write_bytes(content)

        phase = reporter.phase_start(9, FULL_PHASES, "Running final complete verify after repair")
        run_russian_doll(relocated, reporter, "Final full verify", "verify")
        reporter.phase_end("Final full verify", phase)
        completed = True
    finally:
        phase = reporter.phase_start(10, FULL_PHASES, "Cleaning temporary relocation workspace")
        if temporary_root is not None and temporary_root.exists():
            shutil.rmtree(temporary_root)
        reporter.phase_end("Cleanup", phase)

    if not completed:
        raise AssertionError("Full navigation regression did not complete.")

    print_report("Navigation Integrity Regression", reporter)
    print("FULL NAVIGATION REGRESSION: PASS")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Conversation Foundry's Russian Doll V4 navigation regression."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--fast",
        action="store_true",
        help="Run only a read-only full-workspace verify preflight; never a full-regression claim.",
    )
    mode.add_argument(
        "--full",
        action="store_true",
        help="Run the complete relocation/tamper regression (default).",
    )
    parser.add_argument(
        "--heartbeat-seconds",
        type=float,
        default=30.0,
        help="Heartbeat interval for long Russian Doll subprocesses (default: 30 seconds).",
    )
    args = parser.parse_args(argv)
    if args.heartbeat_seconds <= 0:
        parser.error("--heartbeat-seconds must be greater than zero")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    reporter = Reporter(args.heartbeat_seconds)
    if args.fast:
        return run_fast(reporter)
    return run_full(reporter)


if __name__ == "__main__":
    raise SystemExit(main())
