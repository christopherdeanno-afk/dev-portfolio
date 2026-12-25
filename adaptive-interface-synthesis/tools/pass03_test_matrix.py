#!/usr/bin/env python3
"""Run or verify the retained PASS 01 + PASS 02 + PASS 03 test matrix."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPORT = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports" / "PASS_03_TEST_MATRIX.json"
P2 = "26_TESTS.test_pass02_deepened_slice.Pass02DeepenedSliceTests"

MODEL_NAMES = [
    "test_discovers_argument_sections_and_nested_mutex",
    "test_gui_contract_covers_sections_and_relationships",
    "test_required_mutex_rejects_zero_active_members",
    "test_required_mutex_rejects_two_active_members",
    "test_optional_defaults_are_not_reemitted",
    "test_nondefault_values_and_fixed_nargs_serialize",
    "test_gui_contract_mismatch_fails_validation",
    "test_relationship_reference_corruption_fails_model_validation",
    "test_visual_gui_truth_remains_unverified",
    "test_unassigned_group_chain_fails_closed",
    "test_nested_mutex_inside_mutex_fails_closed",
    "test_custom_action_fails_closed",
    "test_dynamic_group_title_fails_closed",
    "test_mutation_campaign_requires_values",
]
BATCHES = [
    ("pass01_regression", ["26_TESTS/test_pass01_vertical_slice.py"], 16),
    ("pass02_model_and_fail_closed", [f"{P2}.{name}" for name in MODEL_NAMES], 14),
    ("pass02_mutation_campaign", [f"{P2}.test_grouped_pipeline_executes_and_records_repair_campaign"], 1),
    ("pass02_customer_privacy", [f"{P2}.test_customer_zip_omits_raw_mutation_history"], 1),
    ("pass02_reproducibility", [f"{P2}.test_package_build_is_byte_reproducible", f"{P2}.test_manifest_declares_reproducibility"], 2),
    ("pass03_multi_operator_and_supervision", ["26_TESTS/test_pass03_multi_operator_supervision.py"], 14),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tracked_hashes() -> dict[str, str]:
    paths = [ROOT / "pyproject.toml"]
    paths += sorted((ROOT / "src" / "adaptive_interface_synthesis").glob("*.py"))
    paths += sorted((ROOT / "26_TESTS").glob("test_*.py"))
    paths += sorted((ROOT / "26_TESTS" / "fixtures").glob("*.py"))
    return {str(path.relative_to(ROOT)): sha256(path) for path in paths}


def run_matrix(report_path: Path) -> int:
    env = dict(os.environ)
    env["PYTHONPATH"] = "src"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    rows: list[dict[str, object]] = []
    failures: list[str] = []
    total = 0
    for label, targets, expected in BATCHES:
        completed = subprocess.run(
            [sys.executable, "-m", "unittest", "-v", *targets],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        merged = completed.stdout + "\n" + completed.stderr
        match = re.search(r"Ran (\d+) tests?", merged)
        observed = int(match.group(1)) if match else None
        ok = completed.returncode == 0 and observed == expected
        if not ok:
            failures.append(label)
        total += observed or 0
        rows.append({
            "label": label,
            "expected_tests": expected,
            "observed_tests": observed,
            "returncode": completed.returncode,
            "status": "PASS" if ok else "FAIL",
        })
    report = {
        "schema_version": 2,
        "status": "PASS" if not failures and total == 48 else "FAIL",
        "expected_total": 48,
        "observed_total": total,
        "failures": failures,
        "batches": rows,
        "tracked_input_sha256": tracked_hashes(),
        "truth_boundary": "48 tests cover retained PASS 01, PASS 02, and PASS 03 behavior only; no general support, sandbox, visual GUI, or release claim.",
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS 03 TEST MATRIX: {report['status']} ({total}/48)")
    for row in rows:
        print(f"- {row['label']}: {row['status']} ({row['observed_tests']}/{row['expected_tests']})")
    return 0 if report["status"] == "PASS" else 1


def verify_report(report_path: Path) -> int:
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"PASS 03 TEST MATRIX REPORT: FAIL — {exc}")
        return 1
    failures: list[str] = []
    if report.get("status") != "PASS" or report.get("observed_total") != 48:
        failures.append("retained report is not a 48/48 PASS")
    expected = report.get("tracked_input_sha256")
    actual = tracked_hashes()
    if expected != actual:
        failures.append("tested source/test/fixture hashes do not match the current workspace")
    print(f"PASS 03 TEST MATRIX REPORT: {'PASS' if not failures else 'FAIL'}")
    for failure in failures:
        print(f"- {failure}")
    return 0 if not failures else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--verify-report", action="store_true")
    args = parser.parse_args()
    report = args.report if args.report.is_absolute() else ROOT / args.report
    return verify_report(report) if args.verify_report else run_matrix(report)


if __name__ == "__main__":
    raise SystemExit(main())
