#!/usr/bin/env python3
"""Run or verify the isolated PASS 01-07 retained test matrix."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_07_TEST_MATRIX.json"
BATCHES = [
    ("pass01_vertical_slice", "26_TESTS.test_pass01_vertical_slice", 16),
    ("pass02_deepened_slice", "26_TESTS.test_pass02_deepened_slice", 18),
    ("pass03_multi_operator_supervision", "26_TESTS.test_pass03_multi_operator_supervision", 14),
    ("pass04_evolutionary_rule_engine", "26_TESTS.test_pass04_evolutionary_rule_engine", 15),
    ("pass05_compositional_expansion", "26_TESTS.test_pass05_compositional_expansion", 19),
    ("pass06_real_project_ingestion", "26_TESTS.test_pass06_real_project_ingestion", 22),
    ("pass07_operational_hardening", "26_TESTS.test_pass07_operational_hardening", 23),
]
EXPECTED_TOTAL = sum(item[2] for item in BATCHES)
RECOVERY_DOC_NAMES = {
    "START_HERE.md", "BREADCRUMB.md", "TODO_FINISH_ME.md", "README.md", "WORKFLOW.md",
    "CHECKLIST.md", "EVIDENCE_LOG.md", "CHANGELOG.md", "HANDOFF.md", "REQUIREMENTS.md",
    "IMPLEMENTATION_PLAN.md", "QA_TEST_PLAN.md", "RELEASE_GATE.md", "INCIDENT_AND_ESCALATION.md",
    "DESIGN_TO_DOC_ALIGNMENT.md", "MASTER_INDEX.md", "STATUS_DASHBOARD.md", "FILE_TREE.md",
    "FILE_TREE.txt", "PROPAGATION_MANIFEST.md",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tracked_hashes() -> dict[str, str]:
    paths = [ROOT / "pyproject.toml", ROOT / "VERSION"]
    paths += sorted((ROOT / "src/adaptive_interface_synthesis").glob("*.py"))
    paths += sorted((ROOT / "26_TESTS").glob("test_*.py"))
    paths += sorted(path for path in (ROOT / "26_TESTS/fixtures").rglob("*") if path.is_file() and path.name not in RECOVERY_DOC_NAMES)
    paths += sorted(path for path in (ROOT / "27_FIXTURE_PROGRAMS/pass06_real_projects").rglob("*") if path.is_file() and path.name not in RECOVERY_DOC_NAMES)
    paths += [ROOT / "tools/pass06_real_ingestion.py", ROOT / "tools/pass07_test_matrix.py"]
    return {str(path.relative_to(ROOT)): sha256(path) for path in paths}


def run_matrix(report_path: Path) -> int:
    env = os.environ.copy()
    env.update({"PYTHONPATH": "src", "PYTHONDONTWRITEBYTECODE": "1"})
    rows: list[dict[str, object]] = []
    observed_total = 0
    for label, module, expected in BATCHES:
        # Use real temporary files rather than PIPE. Some retained timeout fixtures
        # intentionally create descendants; inherited PIPE descriptors can make
        # subprocess.communicate wait after the unittest process has exited.
        with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as stdout_file, tempfile.TemporaryFile(mode="w+", encoding="utf-8") as stderr_file:
            completed = subprocess.run(
                [sys.executable, "-m", "unittest", module, "-q"],
                cwd=ROOT,
                env=env,
                text=True,
                stdout=stdout_file,
                stderr=stderr_file,
                check=False,
                timeout=900,
            )
            stdout_file.seek(0)
            stderr_file.seek(0)
            combined = stdout_file.read() + "\n" + stderr_file.read()
        matches = re.findall(r"Ran\s+(\d+)\s+tests?", combined)
        observed = int(matches[-1]) if matches else 0
        passed = completed.returncode == 0 and observed == expected
        if passed:
            observed_total += observed
        rows.append({
            "label": label,
            "module": module,
            "expected_tests": expected,
            "observed_tests": observed,
            "status": "PASS" if passed else "FAIL",
            "diagnostic_tail": "" if passed else combined[-12000:],
        })
    status = "PASS" if all(row["status"] == "PASS" for row in rows) and observed_total == EXPECTED_TOTAL else "FAIL"
    report = {
        "schema_version": 7,
        "pass_id": "PASS_07_OPERATIONAL_HARDENING",
        "status": status,
        "expected_total": EXPECTED_TOTAL,
        "observed_total": observed_total,
        "batches": rows,
        "process_isolation": {"enabled": True, "process_count": len(rows), "reason": "Each retained pass suite runs in a fresh interpreter to prevent generated-adapter and campaign-state contamination."},
        "tracked_input_sha256": tracked_hashes(),
        "truth_boundary": "127 tests cover retained PASS 01-07 behavior only; no general project support, sandbox, visual GUI, cross-platform, or release claim.",
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS 07 TEST MATRIX: {status} ({observed_total}/{EXPECTED_TOTAL})")
    for row in rows:
        print(f"- {row['label']}: {row['status']} ({row['observed_tests']}/{row['expected_tests']})")
    return 0 if status == "PASS" else 1


def verify_report(report_path: Path) -> int:
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"PASS 07 TEST MATRIX REPORT: FAIL — {exc}")
        return 1
    failures: list[str] = []
    if report.get("status") != "PASS" or report.get("observed_total") != EXPECTED_TOTAL:
        failures.append(f"retained report is not {EXPECTED_TOTAL}/{EXPECTED_TOTAL} PASS")
    if report.get("tracked_input_sha256") != tracked_hashes():
        failures.append("tracked source/test/fixture hashes do not match current workspace")
    if report.get("process_isolation", {}).get("enabled") is not True:
        failures.append("process isolation is not retained")
    print(f"PASS 07 TEST MATRIX REPORT: {'PASS' if not failures else 'FAIL'}")
    for failure in failures:
        print(f"- {failure}")
    return 0 if not failures else 1



def rebind_after_recovery(report_path: Path) -> int:
    """Rebind a passing report after a documentation-only Russian Doll refresh.

    Recovery documents are intentionally excluded from functional test fingerprints.
    Every previously tracked non-recovery input must still match its test-time hash.
    The runner itself is excluded because this mode changes only tracking policy.
    """
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"PASS 07 TEST MATRIX REBIND: FAIL — {exc}")
        return 1
    failures: list[str] = []
    if report.get("status") != "PASS" or report.get("observed_total") != EXPECTED_TOTAL:
        failures.append("retained execution report is not 127/127 PASS")
    old = report.get("tracked_input_sha256", {})
    for rel, expected in old.items():
        path = ROOT / rel
        if Path(rel).name in RECOVERY_DOC_NAMES or rel == "tools/pass07_test_matrix.py":
            continue
        if not path.is_file():
            failures.append(f"functional input missing after recovery refresh: {rel}")
        elif sha256(path) != expected:
            failures.append(f"functional input changed after test execution: {rel}")
    if failures:
        print("PASS 07 TEST MATRIX REBIND: FAIL")
        for failure in failures:
            print(f"- {failure}")
        return 1
    report["schema_version"] = 6
    report["tracked_input_sha256"] = tracked_hashes()
    report["post_test_recovery_refresh"] = {
        "status": "PASS",
        "functional_inputs_unchanged": True,
        "excluded_from_functional_fingerprint": sorted(RECOVERY_DOC_NAMES),
        "reason": "Russian Doll recovery prose is not executable fixture behavior and changed after the retained 127-test execution.",
    }
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("PASS 07 TEST MATRIX REBIND: PASS — functional inputs unchanged; recovery prose excluded")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, default=REPORT)
    parser.add_argument("--verify-report", action="store_true")
    parser.add_argument("--rebind-after-recovery", action="store_true")
    args = parser.parse_args()
    report = args.report if args.report.is_absolute() else ROOT / args.report
    if args.rebind_after_recovery:
        return rebind_after_recovery(report)
    return verify_report(report) if args.verify_report else run_matrix(report)


if __name__ == "__main__":
    raise SystemExit(main())
