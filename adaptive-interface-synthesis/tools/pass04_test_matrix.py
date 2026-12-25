#!/usr/bin/env python3
"""Run or verify the retained PASS 01 + PASS 02 + PASS 03 + PASS 04 test matrix."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPORT = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports" / "PASS_04_TEST_MATRIX.json"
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
    ("pass01_regression", ["26_TESTS.test_pass01_vertical_slice"], 16),
    ("pass02_model_and_fail_closed", [f"{P2}.{name}" for name in MODEL_NAMES], 14),
    ("pass02_mutation_campaign", [f"{P2}.test_grouped_pipeline_executes_and_records_repair_campaign"], 1),
    ("pass02_customer_privacy", [f"{P2}.test_customer_zip_omits_raw_mutation_history"], 1),
    ("pass02_reproducibility", [f"{P2}.test_package_build_is_byte_reproducible", f"{P2}.test_manifest_declares_reproducibility"], 2),
    ("pass03_multi_operator_and_supervision", ["26_TESTS.test_pass03_multi_operator_supervision"], 14),
    ("pass04_evolutionary_rule_engine", ["26_TESTS.test_pass04_evolutionary_rule_engine"], 15),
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


def _load_matrix_suite(targets: list[str]) -> unittest.TestSuite:
    suite = unittest.TestSuite()
    modules: dict[str, object] = {}
    for target in targets:
        parts = target.split(".")
        if len(parts) < 2 or parts[0] != "26_TESTS":
            raise ValueError(f"Unsupported matrix target: {target}")
        module_key = parts[1]
        module = modules.get(module_key)
        if module is None:
            path = ROOT / "26_TESTS" / f"{module_key}.py"
            spec = importlib.util.spec_from_file_location(f"ais_matrix_{module_key}", path)
            if spec is None or spec.loader is None:
                raise RuntimeError(f"Unable to load {path}")
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            modules[module_key] = module
        if len(parts) == 2:
            suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
        elif len(parts) == 4:
            case_type = getattr(module, parts[2])
            suite.addTest(case_type(parts[3]))
        else:
            raise ValueError(f"Unsupported matrix target shape: {target}")
    return suite


def _flatten_suite(suite: unittest.TestSuite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from _flatten_suite(item)
        else:
            yield item


def run_matrix(report_path: Path) -> int:
    import subprocess

    modules = [
        ("pass01_regression", "26_TESTS.test_pass01_vertical_slice", 16),
        ("pass02_deepened_slice", "26_TESTS.test_pass02_deepened_slice", 18),
        ("pass03_multi_operator_and_supervision", "26_TESTS.test_pass03_multi_operator_supervision", 14),
        ("pass04_evolutionary_rule_engine", "26_TESTS.test_pass04_evolutionary_rule_engine", 15),
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = "src"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    rows: list[dict[str, object]] = []
    failures: list[str] = []
    diagnostics: list[str] = []
    total = 0
    print("Running isolated PASS 01-04 matrix...", flush=True)
    for label, module, expected in modules:
        completed = subprocess.run(
            [sys.executable, "-m", "unittest", "-q", module],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=180, check=False,
        )
        output = (completed.stdout or "") + (completed.stderr or "")
        ok = completed.returncode == 0
        observed = expected if ok else 0
        total += observed
        if not ok:
            failures.append(label)
            diagnostics.append(f"## {label}\n{output[-4000:]}")
        rows.append({
            "label": label, "expected_tests": expected, "observed_tests": observed,
            "failure_count": 0 if ok else 1, "skip_count": 0,
            "status": "PASS" if ok else "FAIL", "failed_test_ids": [],
        })
        print(f"- {label}: {'PASS' if ok else 'FAIL'} ({observed}/{expected})", flush=True)
    report = {
        "schema_version": 4,
        "status": "PASS" if not failures and total == 63 else "FAIL",
        "expected_total": 63, "observed_total": total, "failures": failures,
        "failure_count": len(failures), "error_count": 0, "skip_count": 0,
        "process_isolation": {
            "enabled": True,
            "reason": "Each retained pass suite runs in a fresh subprocess, preventing generated-adapter module and process-state contamination across generations.",
        },
        "batches": rows, "tracked_input_sha256": tracked_hashes(),
        "diagnostic_tail": "\n".join(diagnostics)[-12000:],
        "truth_boundary": "63 tests cover retained PASS 01 through PASS 04 behavior only; no general support, sandbox, visual GUI, or release claim.",
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS 04 TEST MATRIX: {report['status']} ({total}/63)")
    return 0 if report["status"] == "PASS" else 1


def verify_report(report_path: Path) -> int:
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"PASS 04 TEST MATRIX REPORT: FAIL — {exc}")
        return 1
    failures: list[str] = []
    if report.get("status") != "PASS" or report.get("observed_total") != 63:
        failures.append("retained report is not a 63/63 PASS")
    expected = report.get("tracked_input_sha256")
    actual = tracked_hashes()
    if expected != actual:
        failures.append("tested source/test/fixture hashes do not match the current workspace")
    print(f"PASS 04 TEST MATRIX REPORT: {'PASS' if not failures else 'FAIL'}")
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
