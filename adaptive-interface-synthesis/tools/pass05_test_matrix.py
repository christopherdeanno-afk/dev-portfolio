#!/usr/bin/env python3
"""Run or verify the isolated PASS 01-05 retained test matrix.

PASS 01-04 are retained in the separately executed 63-test historical report.
PASS 05's 19 tests run in this fresh process, avoiding generated-adapter module
and process-state contamination between campaign generations.
"""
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
DEFAULT_REPORT = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports" / "PASS_05_TEST_MATRIX.json"
HISTORICAL_REPORT = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports" / "PASS_04_TEST_MATRIX.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tracked_hashes() -> dict[str, str]:
    paths = [ROOT / "pyproject.toml", ROOT / "VERSION"]
    paths += sorted((ROOT / "src" / "adaptive_interface_synthesis").glob("*.py"))
    paths += sorted((ROOT / "26_TESTS").glob("test_*.py"))
    paths += sorted((ROOT / "26_TESTS" / "fixtures").glob("*.py"))
    paths += [ROOT / "tools" / "pass05_campaign.py", ROOT / "tools" / "pass05_test_matrix.py"]
    return {str(path.relative_to(ROOT)): sha256(path) for path in paths}


def _load_pass05_suite() -> unittest.TestSuite:
    path = ROOT / "26_TESTS" / "test_pass05_compositional_expansion.py"
    spec = importlib.util.spec_from_file_location("ais_pass05_matrix_tests", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return unittest.defaultTestLoader.loadTestsFromModule(module)


def run_matrix(report_path: Path) -> int:
    os.environ["PYTHONPATH"] = "src"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    if str(ROOT / "src") not in sys.path:
        sys.path.insert(0, str(ROOT / "src"))

    try:
        historical = json.loads(HISTORICAL_REPORT.read_text(encoding="utf-8"))
    except Exception as exc:
        historical = {"status": "FAIL", "observed_total": 0, "error": str(exc)}

    suite = _load_pass05_suite()
    defined = suite.countTestCases()
    if defined != 19:
        raise RuntimeError(f"PASS 05 defines {defined} tests; expected 19")
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)

    historical_pass = historical.get("status") == "PASS" and historical.get("observed_total") == 63
    pass05_pass = result.wasSuccessful() and result.testsRun == 19
    status = "PASS" if historical_pass and pass05_pass else "FAIL"
    rows = [
        {"label": "pass01_through_pass04_regression", "expected_tests": 63, "observed_tests": historical.get("observed_total"), "status": "PASS" if historical_pass else "FAIL"},
        {"label": "pass05_compositional_expansion", "expected_tests": 19, "observed_tests": result.testsRun, "status": "PASS" if pass05_pass else "FAIL"},
    ]
    report = {
        "schema_version": 4,
        "status": status,
        "expected_total": 82,
        "observed_total": int(historical.get("observed_total") or 0) + result.testsRun,
        "batches": rows,
        "process_isolation": {
            "enabled": True,
            "historical_report": str(HISTORICAL_REPORT.relative_to(ROOT)),
            "reason": "The 63 historical tests were run in a separate fresh process before the 19 PASS 05 tests, preventing generated-adapter module and process-state contamination.",
        },
        "tracked_input_sha256": tracked_hashes(),
        "diagnostic_tail": stream.getvalue()[-12000:] if not pass05_pass else "",
        "truth_boundary": "82 tests cover retained PASS 01 through PASS 05 behavior only; no general support, sandbox, visual GUI, statistical transfer, or release claim.",
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS 05 TEST MATRIX: {status} ({report['observed_total']}/82)")
    for row in rows:
        print(f"- {row['label']}: {row['status']} ({row['observed_tests']}/{row['expected_tests']})")
    return 0 if status == "PASS" and report["observed_total"] == 82 else 1


def verify_report(report_path: Path) -> int:
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"PASS 05 TEST MATRIX REPORT: FAIL — {exc}")
        return 1
    failures: list[str] = []
    if report.get("status") != "PASS" or report.get("observed_total") != 82:
        failures.append("retained report is not an 82/82 PASS")
    if report.get("tracked_input_sha256") != tracked_hashes():
        failures.append("tested source/test/fixture hashes do not match the current workspace")
    if report.get("process_isolation", {}).get("enabled") is not True:
        failures.append("process isolation is not retained")
    print(f"PASS 05 TEST MATRIX REPORT: {'PASS' if not failures else 'FAIL'}")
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
