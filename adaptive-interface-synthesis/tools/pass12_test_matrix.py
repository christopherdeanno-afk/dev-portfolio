#!/usr/bin/env python3
"""Run or aggregate isolated PASS 01-12 regression batch receipts."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_TEST_MATRIX.json"
RECEIPTS = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass12_test_batches"

PASS08_CLASS = "26_TESTS.test_pass08_external_corpus_expansion.Pass08ExternalCorpusExpansionTests"
PASS08_A = [f"{PASS08_CLASS}.test_{index:02d}_{name}" for index, name in [
    (1, "identifies_single_wheel_console_script"),
    (2, "retains_dependency_contract"),
    (3, "multiple_entry_points_fail_without_selection"),
    (4, "explicit_entry_point_selection_is_exact"),
    (5, "unknown_entry_point_fails_closed"),
    (6, "filetype_maps_to_path"),
    (7, "store_const_flags_have_distinct_controls"),
    (8, "runtime_default_is_preserved_by_omission"),
    (9, "version_action_is_not_a_user_control"),
    (10, "explicit_parse_args_argv_is_supported"),
]]
PASS08_B = [f"{PASS08_CLASS}.test_{index:02d}_{name}" for index, name in [
    (11, "optional_positional_mutex_is_supported"),
    (12, "dependency_bearing_help_uses_host_runtime"),
    (13, "nested_subcommands_still_fail_closed"),
    (14, "custom_parser_subclass_still_fails_closed"),
    (15, "unresolved_dynamic_choices_still_fail_closed"),
    (16, "campaign_counts_are_exact"),
    (17, "every_external_payload_remained_immutable"),
    (18, "all_accepted_packages_exist_with_retained_hashes"),
    (19, "customer_model_has_pass08_dependency_boundary"),
    (20, "cli_exposes_entry_point_selection_and_pass08_version"),
]]

BATCHES: list[tuple[str, list[str], int]] = [
    ("pass01_vertical_slice", ["26_TESTS.test_pass01_vertical_slice"], 16),
    ("pass02_deepened_slice", ["26_TESTS.test_pass02_deepened_slice"], 18),
    ("pass03_multi_operator_supervision", ["26_TESTS.test_pass03_multi_operator_supervision"], 14),
    ("pass04_evolutionary_rule_engine", ["26_TESTS.test_pass04_evolutionary_rule_engine"], 15),
    ("pass05_compositional_expansion", ["26_TESTS.test_pass05_compositional_expansion"], 19),
    ("pass06_real_project_ingestion", ["26_TESTS.test_pass06_real_project_ingestion"], 22),
    ("pass07_operational_hardening", ["26_TESTS.test_pass07_operational_hardening"], 23),
    ("pass08_external_corpus_a", PASS08_A, 10),
    ("pass08_external_corpus_b", PASS08_B, 10),
    ("pass09_whole_project_coherence", ["26_TESTS.test_pass09_whole_project_coherence"], 20),
    ("pass10_behavioral_challenger", ["26_TESTS.test_pass10_behavioral_challenger"], 24),
    ("pass11_behavioral_reconciliation", ["26_TESTS.test_pass11_behavioral_reconciliation"], 29),
    ("pass12_gui_validation", ["26_TESTS.test_pass12_gui_validation"], 38),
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
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _is_transient_python_cache(path: Path) -> bool:
    return "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}


def tracked_hashes() -> dict[str, str]:
    paths = [ROOT / "pyproject.toml", ROOT / "VERSION"]
    paths += sorted((ROOT / "src/adaptive_interface_synthesis").rglob("*.py"))
    paths += sorted((ROOT / "26_TESTS").glob("test_*.py"))
    paths += sorted(
        path for path in (ROOT / "26_TESTS/fixtures").rglob("*")
        if path.is_file() and path.name not in RECOVERY_DOC_NAMES
    )
    paths += sorted(
        path for path in (ROOT / "27_FIXTURE_PROGRAMS/pass06_real_projects").rglob("*")
        if path.is_file() and path.name not in RECOVERY_DOC_NAMES
    )
    paths += sorted((ROOT / "tools").glob("pass09_*.py"))
    paths += sorted((ROOT / "tools").glob("pass10_*.py"))
    paths += sorted((ROOT / "tools").glob("pass11_*.py"))
    paths += sorted((ROOT / "tools").glob("pass12_*.py"))
    paths += [
        ROOT / "tools/russian_doll.py",
        ROOT / "tools/fill_navigation_docs.py",
        ROOT / "russian_doll_config.json",
    ]
    paths += sorted(path for path in (ROOT / "27_FIXTURE_PROGRAMS/pass12_gui_fixtures").rglob("*") if path.is_file() and path.name not in RECOVERY_DOC_NAMES)
    paths += [ROOT / "tools/project_gate.py"]
    return {
        str(path.relative_to(ROOT)): sha256(path)
        for path in paths
        if path.is_file() and not _is_transient_python_cache(path)
    }


def snapshot_digest(values: dict[str, str]) -> str:
    digest = hashlib.sha256()
    for name, value in sorted(values.items()):
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(value.encode("ascii"))
        digest.update(b"\0")
    return digest.hexdigest()


def run_batch(label: str) -> int:
    matches = [row for row in BATCHES if row[0] == label]
    if len(matches) != 1:
        print(f"unknown batch: {label}", file=sys.stderr)
        return 2
    label, targets, expected = matches[0]
    env = os.environ.copy()
    env.update({"PYTHONPATH": "src", "PYTHONDONTWRITEBYTECODE": "1"})
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as out, tempfile.TemporaryFile(mode="w+", encoding="utf-8") as err:
        completed = subprocess.run(
            [sys.executable, "-m", "unittest", "-q", *targets],
            cwd=ROOT,
            env=env,
            text=True,
            stdout=out,
            stderr=err,
            check=False,
            timeout=1200,
        )
        out.seek(0)
        err.seek(0)
        combined = out.read() + "\n" + err.read()
    counts = re.findall(r"Ran\s+(\d+)\s+tests?", combined)
    observed = int(counts[-1]) if counts else 0
    hashes = tracked_hashes()
    passed = completed.returncode == 0 and observed == expected
    receipt = {
        "schema_version": 1,
        "pass_id": "PASS_12_GUI_VALIDATION",
        "label": label,
        "targets": targets,
        "expected_tests": expected,
        "observed_tests": observed,
        "status": "PASS" if passed else "FAIL",
        "tracked_input_digest": snapshot_digest(hashes),
        "tracked_input_sha256": hashes,
        "diagnostic_tail": "" if passed else combined[-12000:],
    }
    RECEIPTS.mkdir(parents=True, exist_ok=True)
    (RECEIPTS / f"{label}.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{label}: {receipt['status']} ({observed}/{expected})")
    return 0 if passed else 1


def aggregate() -> int:
    failures: list[str] = []
    rows: list[dict] = []
    for label, targets, expected in BATCHES:
        path = RECEIPTS / f"{label}.json"
        if not path.is_file():
            failures.append(f"missing receipt: {label}")
            continue
        row = json.loads(path.read_text(encoding="utf-8"))
        rows.append(row)
        if row.get("status") != "PASS" or row.get("observed_tests") != expected or row.get("targets") != targets:
            failures.append(f"invalid receipt: {label}")
    current = tracked_hashes()
    digest = snapshot_digest(current)
    for row in rows:
        if row.get("tracked_input_digest") != digest or row.get("tracked_input_sha256") != current:
            failures.append(f"tracked inputs differ for {row.get('label')}")
    observed = sum(int(row.get("observed_tests", 0)) for row in rows if row.get("status") == "PASS")
    status = "PASS" if not failures and observed == EXPECTED_TOTAL and len(rows) == len(BATCHES) else "FAIL"
    report = {
        "schema_version": 12,
        "pass_id": "PASS_12_GUI_VALIDATION",
        "status": status,
        "expected_total": EXPECTED_TOTAL,
        "observed_total": observed,
        "batches": rows,
        "process_isolation": {
            "enabled": True,
            "process_count": len(rows),
            "mode": "independent top-level receipts followed by immutable aggregation",
            "reason": "Prevents generated-adapter, evolutionary-campaign, external-help, thread, and process-state contamination.",
        },
        "tracked_input_digest": digest,
        "tracked_input_sha256": current,
        "truth_boundary": f"{EXPECTED_TOTAL} tests cover retained PASS 01-12 behavior and whole-project coherence only; they do not prove general CLI support, general black-box promotion, sandboxing, visual GUI correctness, cross-platform support, or release readiness.",
        "failures": failures,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS 12 TEST MATRIX: {status} ({observed}/{EXPECTED_TOTAL})")
    for failure in failures:
        print("-", failure)
    return 0 if status == "PASS" else 1


def verify() -> int:
    try:
        report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as exc:
        print("PASS 12 TEST MATRIX REPORT: FAIL", exc)
        return 1
    failures: list[str] = []
    if report.get("status") != "PASS" or report.get("observed_total") != EXPECTED_TOTAL:
        failures.append(f"retained report is not {EXPECTED_TOTAL}/{EXPECTED_TOTAL} PASS")
    current = tracked_hashes()
    if report.get("tracked_input_sha256") != current:
        failures.append("tracked source/test hashes changed")
    print("PASS 12 TEST MATRIX REPORT:", "PASS" if not failures else "FAIL")
    for failure in failures:
        print("-", failure)
    return 0 if not failures else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", choices=[item[0] for item in BATCHES])
    parser.add_argument("--aggregate", action="store_true")
    parser.add_argument("--verify-report", action="store_true")
    args = parser.parse_args()
    if args.batch:
        return run_batch(args.batch)
    if args.aggregate:
        return aggregate()
    if args.verify_report:
        return verify()
    parser.error("choose --batch, --aggregate, or --verify-report")


if __name__ == "__main__":
    raise SystemExit(main())
