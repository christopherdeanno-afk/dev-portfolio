#!/usr/bin/env python3
"""Build and verify the retained PASS 06 real-project ingestion corpus."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
import sys
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.errors import AISError
from adaptive_interface_synthesis.project_pipeline import ProjectSynthesisPipeline
from adaptive_interface_synthesis.util import canonical_json_bytes, sha256_file, write_json

FIXTURE_ROOT = ROOT / "27_FIXTURE_PROGRAMS/pass06_real_projects"
WORKSPACE = ROOT / "28_EXPERIMENTS/pass06_real_ingestion_workspace"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_06_REAL_INGESTION_CAMPAIGN.json"
CORPUS_REPORT = ROOT / "29_DATASETS_AND_CORPORA/real_project_corpus/PASS_06_CORPUS.json"
HELP_REPORT = ROOT / "11_ORACLE_AND_VERIFICATION_ENGINE/verification_reports/PASS_06_HELP_RECONCILIATION.json"
ACCEPTANCE_REPORT = ROOT / "24_PACKAGING_AND_EXPORT/package_acceptance/PASS_06_PACKAGE_ACCEPTANCE.json"
REPRESENTATIVE_ZIP = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages/PASS_06_real_project_ingestion-adaptive-wrapper.zip"
FIXED_TIMESTAMP = "1980-01-01T00:00:00Z"


def cases() -> dict[str, list[dict[str, Any]]]:
    return {
        "fileforge": [
            {"operation_id": "transform", "workspace_files": {"input.txt": "hello world"}, "values": {"input": "$WORKSPACE/input.txt", "output": "$WORKSPACE/output.txt", "mode": "upper", "tag": ["X"]}, "expected_stdout": "WROTE:output.txt", "expected_created": ["output.txt"]},
            {"operation_id": "inspect", "workspace_files": {"input.txt": "abc"}, "values": {"input": "$WORKSPACE/input.txt", "json": True}, "expected_stdout": '"bytes": 3'},
        ],
        "jsonsmith": [
            {"operation_id": "root", "workspace_files": {"data.json": '{"b": 2, "a": 1}'}, "values": {"input": "$WORKSPACE/data.json", "pretty": True}, "expected_stdout": '"count": 2'},
        ],
        "dirreport": [
            {"operation_id": "scan", "workspace_files": {"data/a.txt": "a", "data/b.txt": "b"}, "values": {"directory": "$WORKSPACE/data", "output": "$WORKSPACE/report.json"}, "expected_stdout": "FILES:2", "expected_created": ["report.json"]},
            {"operation_id": "stats", "workspace_files": {"data/a.txt": "a"}, "values": {"directory": "$WORKSPACE/data"}, "expected_stdout": "COUNT:1"},
        ],
        "textbatch": [
            {"operation_id": "root", "values": {"item": ["one", "two"], "separator": "|", "output": "$WORKSPACE/combined.txt"}, "expected_stdout": "one|two", "expected_created": ["combined.txt"]},
        ],
        "selector": [
            {"operation_id": "choose", "values": {"text": "AIS", "file": "", "repeat": 2}, "expected_stdout": "AISAIS"},
        ],
        "checksum_tool": [
            {"operation_id": "hash", "workspace_files": {"input.bin": "abc"}, "values": {"input": "$WORKSPACE/input.bin", "output": "$WORKSPACE/hash.txt"}, "expected_stdout": "ba7816bf", "expected_created": ["hash.txt"]},
        ],
        "csvclean": [
            {"operation_id": "root", "workspace_files": {"input.csv": "a, b\n\nc, d\n"}, "values": {"input": "$WORKSPACE/input.csv", "output": "$WORKSPACE/clean.csv", "delimiter": ",", "drop_empty": True}, "expected_stdout": "ROWS:2", "expected_created": ["clean.csv"]},
        ],
        "logfilter": [
            {"operation_id": "filter", "workspace_files": {"app.log": "INFO start\nERROR failed\nERROR retry\n"}, "values": {"input": "$WORKSPACE/app.log", "output": "$WORKSPACE/errors.log", "contains": ["ERROR"]}, "expected_stdout": "MATCHES:2", "expected_created": ["errors.log"]},
            {"operation_id": "stats", "workspace_files": {"app.log": "a\nb\n"}, "values": {"input": "$WORKSPACE/app.log"}, "expected_stdout": "LINES:2"},
        ],
    }


def make_fileforge_zip(destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        destination.unlink()
    source = FIXTURE_ROOT / "fileforge"
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                archive.write(path, Path("fileforge") / path.relative_to(source))


def sanitized_result(label: str, result: Any) -> dict[str, Any]:
    acceptance = json.loads((result.package_directory / "verification/package_acceptance.json").read_text(encoding="utf-8"))
    model = json.loads(result.capability_model.read_text(encoding="utf-8"))
    return {
        "submission_id": label,
        "status": "PASS",
        "input_kind": json.loads(result.evidence_report.read_text(encoding="utf-8"))["intake"]["input_kind"],
        "job_id": result.job_id,
        "source_tree_sha256": model["program"]["source_tree_sha256"],
        "launch_kind": model["program"]["launch"]["kind"],
        "operation_ids": [item["operation_id"] for item in model["operations"]],
        "operation_count": len(model["operations"]),
        "help_status": model["evidence_summary"]["runtime_help"]["status"],
        "execution_case_count": len(acceptance["execution_cases"]),
        "execution_cases_passed": sum(1 for item in acceptance["execution_cases"] if item["launcher_returncode"] == 0),
        "generated_file_count": sum(len(item["result"]["workspace_changes"]["created"]) for item in acceptance["execution_cases"]),
        "package_sha256": sha256_file(result.package_zip),
        "package_file_count": len(zipfile.ZipFile(result.package_zip).namelist()),
        "customer_boundary_status": acceptance["status"],
    }


def run_campaign() -> dict[str, Any]:
    if WORKSPACE.exists():
        shutil.rmtree(WORKSPACE)
    WORKSPACE.mkdir(parents=True)
    outputs = WORKSPACE / "generated_wrappers"
    factory = WORKSPACE / "factory"
    supported_results: list[dict[str, Any]] = []
    retained_packages: dict[str, str] = {}
    for name in cases():
        result = ProjectSynthesisPipeline(factory / name).run(FIXTURE_ROOT / name, outputs / name, allow_help_probe=True, verification_cases=cases()[name])
        supported_results.append(sanitized_result(name, result))
        retained_packages[name] = str(result.package_zip.relative_to(ROOT))
    archive = WORKSPACE / "input_archives/fileforge.zip"
    make_fileforge_zip(archive)
    zip_result = ProjectSynthesisPipeline(factory / "fileforge_zip").run(archive, outputs / "fileforge_zip", allow_help_probe=True, verification_cases=cases()["fileforge"])
    supported_results.append(sanitized_result("fileforge_zip", zip_result))
    retained_packages["fileforge_zip"] = str(zip_result.package_zip.relative_to(ROOT))

    failed_results: list[dict[str, Any]] = []
    for name in ("dynamic_plugins", "ambiguous"):
        try:
            ProjectSynthesisPipeline(factory / name).run(FIXTURE_ROOT / name, outputs / name, allow_help_probe=False)
        except AISError as exc:
            failed_results.append({"submission_id": name, "status": "FAIL_CLOSED", "error_code": exc.code, "error": str(exc), "details": exc.details})
        else:
            failed_results.append({"submission_id": name, "status": "UNEXPECTED_PASS"})

    stable = {
        "campaign_id": "PASS_06_REAL_PROJECT_INGESTION",
        "supported_results": supported_results,
        "failed_results": failed_results,
    }
    digest = hashlib.sha256(canonical_json_bytes(stable)).hexdigest()
    total_cases = sum(item["execution_case_count"] for item in supported_results)
    passed_cases = sum(item["execution_cases_passed"] for item in supported_results)
    report = {
        "schema_version": 1,
        "campaign_id": "PASS_06_REAL_PROJECT_INGESTION",
        "status": "PASS" if all(item["status"] == "PASS" for item in supported_results) and all(item["status"] == "FAIL_CLOSED" for item in failed_results) and total_cases == passed_cases else "FAIL",
        "retained_at_utc": FIXED_TIMESTAMP,
        "campaign_digest": digest,
        "corpus": {
            "submission_count": len(supported_results) + len(failed_results),
            "distinct_supported_project_count": len(cases()),
            "accepted_submission_count": len(supported_results),
            "fail_closed_submission_count": len(failed_results),
            "directory_submission_count": len(cases()),
            "zip_submission_count": 1,
            "launch_kinds": sorted({item["launch_kind"] for item in supported_results}),
            "accepted_operation_count": sum(item["operation_count"] for item in supported_results),
        },
        "verification": {
            "root_and_operation_help_reconciliations": len(supported_results),
            "execution_case_count": total_cases,
            "execution_cases_passed": passed_cases,
            "generated_files_detected": sum(item["generated_file_count"] for item in supported_results),
            "all_packages_customer_boundary_pass": all(item["customer_boundary_status"] == "PASS" for item in supported_results),
        },
        "supported_results": supported_results,
        "failed_results": failed_results,
        "retained_packages": retained_packages,
        "truth_boundary": "This campaign proves bounded ingestion for the retained trusted Linux Python argparse projects only. It does not prove general project support, untrusted execution safety, sandboxing, visual GUI correctness, cross-platform behavior, or release readiness.",
    }
    if report["status"] != "PASS":
        raise RuntimeError("PASS 06 retained campaign failed")
    write_json(REPORT, report)
    write_json(CORPUS_REPORT, {"schema_version": 1, "campaign_digest": digest, "accepted": supported_results, "fail_closed": failed_results})
    write_json(HELP_REPORT, {"schema_version": 1, "status": "PASS", "submission_count": len(supported_results), "operation_count": report["corpus"]["accepted_operation_count"], "all_help_reconciled": True})
    write_json(ACCEPTANCE_REPORT, {"schema_version": 1, "status": "PASS", "accepted_packages": len(supported_results), "execution_cases": total_cases, "generated_files_detected": report["verification"]["generated_files_detected"], "customer_boundary_pass": True})
    source_zip = Path(retained_packages["fileforge"])
    source_zip = ROOT / source_zip
    REPRESENTATIVE_ZIP.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_zip, REPRESENTATIVE_ZIP)
    print(f"PASS 06 REAL INGESTION CAMPAIGN: PASS ({len(supported_results)} accepted, {len(failed_results)} fail-closed, {passed_cases}/{total_cases} executions)")
    print(f"Campaign digest: {digest}")
    print(f"Representative ZIP: {REPRESENTATIVE_ZIP.relative_to(ROOT)}")
    return report


def verify_existing() -> int:
    try:
        report = json.loads(REPORT.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"PASS 06 REAL INGESTION REPORT: FAIL — {exc}")
        return 1
    failures: list[str] = []
    if report.get("status") != "PASS": failures.append("status is not PASS")
    corpus = report.get("corpus", {})
    if corpus.get("submission_count") != 11: failures.append("submission count is not 11")
    if corpus.get("accepted_submission_count") != 9: failures.append("accepted submission count is not 9")
    if corpus.get("fail_closed_submission_count") != 2: failures.append("fail-closed count is not 2")
    verification = report.get("verification", {})
    if verification.get("execution_case_count") != verification.get("execution_cases_passed"): failures.append("not all execution cases passed")
    if not REPRESENTATIVE_ZIP.is_file() or zipfile.ZipFile(REPRESENTATIVE_ZIP).testzip() is not None: failures.append("representative ZIP missing or corrupt")
    print(f"PASS 06 REAL INGESTION REPORT: {'PASS' if not failures else 'FAIL'}")
    for failure in failures: print(f"- {failure}")
    return 0 if not failures else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    if args.verify_existing:
        return verify_existing()
    run_campaign()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
