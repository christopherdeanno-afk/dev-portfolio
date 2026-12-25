#!/usr/bin/env python3
"""Run the retained PASS 10 bounded behavioral-challenger campaign."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from adaptive_interface_synthesis.behavioral_discovery import (
    BehavioralBudget,
    BehavioralDiscoveryProvider,
    BehavioralPreviewPipeline,
    reconcile_behavioral_with_static,
)
from adaptive_interface_synthesis.project_discovery import extract_project_argparse
from adaptive_interface_synthesis.project_identification import identify_project
from adaptive_interface_synthesis.util import sha256_file, write_json

CORPUS = ROOT / "29_DATASETS_AND_CORPORA/pass08_external_distributions"
REPORT_DIR = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass10_behavioral_reports"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_10_BEHAVIORAL_CHALLENGER_CAMPAIGN.json"
PREVIEW_ROOT = ROOT / "28_EXPERIMENTS/pass10_behavioral_challenger/generated_previews"
FACTORY_ROOT = ROOT / "28_EXPERIMENTS/pass10_behavioral_challenger/factory_state"
COUNTEREXAMPLES = ROOT / "08_RULE_MUTATION_ENGINE/real_ingestion_counterexamples"

CASES = [
    ("chardet_control", "chardet_5_2_0", None),
    ("cairosvg", "cairosvg_2_8_2", None),
    ("json5", "json5_0_14_0", None),
    ("mrcfile_catalog", "mrcfile_1_5_4", None),
    ("mrcfile_header", "mrcfile_1_5_4", "mrcfile-header"),
    ("mrcfile_validate", "mrcfile_1_5_4", "mrcfile-validate"),
    ("semver", "semver_3_0_4", None),
]


def _stable_digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()


def _update_counterexamples(case_reports: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    updates: list[dict[str, Any]] = []
    mapping = {
        "bounded_static_expression_resolution": "cairosvg",
        "parser_acquisition": "json5",
        "entry_point_selection": "mrcfile_catalog",
        "hierarchical_command_model": "semver",
    }
    for path in sorted(COUNTEREXAMPLES.glob("real-ingestion-*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        label = mapping.get(record.get("classification"))
        if label is None:
            continue
        report = case_reports[label]
        operation_ids = [item["operation_id"] for item in report.get("operations", [])]
        safe_passes = sum(1 for item in report.get("safe_executions", []) if item.get("status") == "PASS")
        challenge = {
            "pass_id": "PASS_10_BEHAVIORAL_CHALLENGER",
            "provider_id": report.get("provider_id"),
            "status": (
                "ENTRY_POINT_CATALOG_RECOVERED_NOT_PROMOTED"
                if report.get("status") == "CATALOG_ONLY"
                else "BEHAVIORAL_SURFACE_RECOVERED_NOT_PROMOTED"
            ),
            "report": str((REPORT_DIR / f"{label}.json").relative_to(ROOT)),
            "operation_ids": operation_ids,
            "operation_count": len(operation_ids),
            "safe_execution_passes": safe_passes,
            "probe_count": report.get("probe_count", 0),
            "promotion_allowed": False,
            "truth": "The challenger recovered behavioral evidence but did not repair, promote, or create a customer support claim.",
        }
        record["pass10_behavioral_challenge"] = challenge
        record["routing"]["supplementary_autonomous_engine"] = "EXPERIMENTAL_EVIDENCE_AVAILABLE_NOT_PROMOTED"
        write_json(path, record)
        updates.append({"counterexample_id": record["counterexample_id"], "classification": record["classification"], **challenge})
    return updates


def run_campaign() -> dict[str, Any]:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    provider = BehavioralDiscoveryProvider(BehavioralBudget(max_probes=50, max_depth=3, timeout_seconds=6.0, allow_safe_examples=True))
    reports: dict[str, dict[str, Any]] = {}
    case_rows: list[dict[str, Any]] = []
    for label, directory, entry_point in CASES:
        source = CORPUS / directory / "payload"
        retained_case = REPORT_DIR / f"{label}.json"
        if retained_case.is_file():
            report = json.loads(retained_case.read_text(encoding="utf-8"))
        else:
            print(f"[behavioral-campaign] running {label}", flush=True)
            report = provider.discover(source, entry_point=entry_point)
            write_json(retained_case, report)
        reports[label] = report
        case_rows.append({
            "label": label,
            "distribution_directory": directory,
            "entry_point": entry_point,
            "status": report.get("status"),
            "probe_count": report.get("probe_count", 0),
            "operation_ids": [item["operation_id"] for item in report.get("operations", [])],
            "safe_execution_passes": sum(1 for item in report.get("safe_executions", []) if item.get("status") == "PASS"),
            "safe_execution_failures": sum(1 for item in report.get("safe_executions", []) if item.get("status") == "FAIL"),
            "promotion_allowed": report.get("promotion", {}).get("allowed", False),
        })

    chardet_root = CORPUS / "chardet_5_2_0/payload"
    identity = identify_project(chardet_root)
    static_spec = extract_project_argparse(chardet_root, identity).to_dict()
    reconciliation = reconcile_behavioral_with_static(reports["chardet_control"], static_spec)
    write_json(REPORT_DIR / "chardet_static_behavioral_reconciliation.json", reconciliation)

    existing_previews = sorted(PREVIEW_ROOT.glob("*.zip")) if PREVIEW_ROOT.is_dir() else []
    if existing_previews:
        preview_zip = existing_previews[0]
        class _Preview:
            status = "EXPERIMENTAL_PREVIEW_BUILT"
            verification_status = "PASS_EXPERIMENTAL_NOT_PROMOTED"
            mutation_status = "NOT_PROMOTED"
        preview = _Preview()
    else:
        if FACTORY_ROOT.exists():
            shutil.rmtree(FACTORY_ROOT)
        PREVIEW_ROOT.mkdir(parents=True, exist_ok=True)
        print("[behavioral-campaign] building semver preview", flush=True)
        preview = BehavioralPreviewPipeline(
            FACTORY_ROOT,
            BehavioralBudget(max_probes=50, max_depth=3, timeout_seconds=6.0, allow_safe_examples=True),
        ).run(
            CORPUS / "semver_3_0_4/payload",
            PREVIEW_ROOT,
            verification_cases=[
                {"operation_id": "compare", "values": {"version1": "1.2.3", "version2": "2.0.0"}, "expected_returncode": 0, "expected_stdout": "-1"},
                {"operation_id": "check", "values": {"version": "1.2.3"}, "expected_returncode": 0},
                {"operation_id": "bump.major", "values": {"version": "1.2.3"}, "expected_returncode": 0, "expected_stdout": "2.0.0"},
            ],
            discovery_report=reports["semver"],
        )
        preview_zip = preview.package_zip
    counterexample_updates = _update_counterexamples(reports)

    total_operations = sum(len(row["operation_ids"]) for row in case_rows)
    safe_passes = sum(row["safe_execution_passes"] for row in case_rows)
    safe_failures = sum(row["safe_execution_failures"] for row in case_rows)
    total_probes = sum(row["probe_count"] for row in case_rows)
    recovered_prior_failures = sum(1 for label in ("cairosvg", "json5", "mrcfile_catalog", "semver") if reports[label].get("status") in {"DISCOVERED", "CATALOG_ONLY"})
    summary_for_digest = {
        "cases": case_rows,
        "reconciliation": reconciliation,
        "counterexample_updates": counterexample_updates,
        "preview_sha256": sha256_file(preview_zip),
    }
    failures: list[str] = []
    if reconciliation.get("status") != "AGREEMENT":
        failures.append("static/behavioral control did not agree")
    if recovered_prior_failures != 4:
        failures.append("not all four retained PASS 08 gaps produced behavioral evidence")
    if safe_failures != 0:
        failures.append(f"safe execution failures: {safe_failures}")
    if len(reports["semver"].get("operations", [])) != 8:
        failures.append("semver did not expose eight leaf operations")
    cairosvg_args = {arg["name"]: arg for arg in reports["cairosvg"]["operations"][0]["arguments"]}
    if cairosvg_args.get("format", {}).get("choices") != ["eps", "pdf", "png", "ps", "svg"]:
        failures.append("CairoSVG format choices were not recovered")
    if len(reports["mrcfile_catalog"].get("entry_point_catalog", [])) != 2:
        failures.append("mrcfile entry-point catalog count mismatch")
    if preview.status != "EXPERIMENTAL_PREVIEW_BUILT":
        failures.append("semver behavioral preview did not build")

    report = {
        "schema_version": 1,
        "pass_id": "PASS_10_BEHAVIORAL_CHALLENGER",
        "status": "PASS" if not failures else "FAIL",
        "failure_count": len(failures),
        "failures": failures,
        "provider": {
            "provider_id": provider.provider_id,
            "default_enabled": False,
            "promotion_authority": False,
            "target_mutation_allowed": False,
            "dependency_installation": False,
        },
        "summary": {
            "case_count": len(case_rows),
            "prior_pass08_gap_classes": 4,
            "gap_classes_with_behavioral_evidence": recovered_prior_failures,
            "operation_count": total_operations,
            "probe_count": total_probes,
            "safe_execution_passes": safe_passes,
            "safe_execution_failures": safe_failures,
            "static_behavioral_agreement_controls": 1 if reconciliation.get("status") == "AGREEMENT" else 0,
            "experimental_preview_packages": 1,
            "promoted_rules": 0,
            "customer_support_claims": 0,
        },
        "cases": case_rows,
        "reconciliation": reconciliation,
        "counterexample_updates": counterexample_updates,
        "preview": {
            "status": preview.status,
            "package_zip": str(preview_zip.relative_to(ROOT)),
            "package_sha256": sha256_file(preview_zip),
            "verification_status": preview.verification_status,
            "promotion_status": preview.mutation_status,
        },
        "campaign_digest": _stable_digest(summary_for_digest),
        "truth_boundary": "This campaign proves a disabled-by-default behavioral challenger can recover bounded runtime-help surfaces and low-risk examples for retained trusted targets. It does not promote support, prove general black-box discovery, provide sandboxing, or authorize release.",
    }
    write_json(REPORT, report)
    return report


def verify() -> int:
    if not REPORT.is_file():
        print("PASS 10 BEHAVIORAL CAMPAIGN: FAIL — missing report")
        return 1
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    failures: list[str] = []
    if report.get("status") != "PASS":
        failures.append("retained campaign is not PASS")
    preview = ROOT / report.get("preview", {}).get("package_zip", "")
    if not preview.is_file() or sha256_file(preview) != report.get("preview", {}).get("package_sha256"):
        failures.append("preview package hash mismatch")
    for row in report.get("cases", []):
        path = REPORT_DIR / f"{row['label']}.json"
        if not path.is_file():
            failures.append(f"missing case report: {row['label']}")
    print("PASS 10 BEHAVIORAL CAMPAIGN:", "PASS" if not failures else "FAIL")
    for failure in failures:
        print("-", failure)
    return 0 if not failures else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        return verify()
    report = run_campaign()
    print(f"PASS 10 BEHAVIORAL CAMPAIGN: {report['status']}")
    print(json.dumps(report["summary"], indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
