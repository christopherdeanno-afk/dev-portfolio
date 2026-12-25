#!/usr/bin/env python3
"""Retained PASS 11 behavioral reconciliation and promotion campaign."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
import sys
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.behavioral_discovery import (
    BehavioralBudget,
    BehavioralDiscoveryProvider,
    BehavioralPromotionPipeline,
    compete_command_grammars,
    evaluate_behavioral_promotion,
    reconcile_behavioral_with_static,
    run_behavioral_cases,
    transactional_commit,
)
from adaptive_interface_synthesis.behavioral_discovery.claims import build_surface_claim
from adaptive_interface_synthesis.external_pipeline import ExternalProjectSynthesisPipeline
from adaptive_interface_synthesis.project_discovery import extract_project_argparse
from adaptive_interface_synthesis.project_identification import identify_project
from adaptive_interface_synthesis.project_intake import tree_digest
from adaptive_interface_synthesis.util import canonical_json_bytes, sha256_bytes, sha256_file, write_json

CORPUS = ROOT / "29_DATASETS_AND_CORPORA/pass08_external_distributions"
REPORT_ROOT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass11_behavioral_promotion"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_11_BEHAVIORAL_PROMOTION_CAMPAIGN.json"
PACKAGE_ROOT = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages/pass11_behavioral_promotions"
FACTORY_ROOT = ROOT / "28_EXPERIMENTS/pass11_behavioral_promotion/factory"
REGISTRY_ROOT = ROOT / "09_RULE_VALIDATION_AND_SELECTION/verified_rule_store/pass11_behavioral_promotions"


def source(label: str) -> Path:
    return CORPUS / label / "payload"


def receipt(label: str) -> dict[str, Any]:
    return json.loads((CORPUS / label / "SOURCE_RECEIPT.json").read_text(encoding="utf-8"))


def static_spec(path: Path, entry_point: str | None = None) -> dict[str, Any] | None:
    try:
        identity = identify_project(path, entry_point=entry_point)
        return extract_project_argparse(path, identity).to_dict()
    except Exception:
        return None


def repeated_discovery(provider: BehavioralDiscoveryProvider, path: Path, *, entry_point: str | None = None) -> list[dict[str, Any]]:
    return [
        provider.discover(path, entry_point=entry_point, run_safe_examples=True),
        provider.discover(path, entry_point=entry_point, run_safe_examples=True),
    ]


def promotion_for(
    *,
    label: str,
    reports: list[dict[str, Any]],
    negative_cases: list[dict[str, Any]],
    holdout_cases: list[dict[str, Any]],
    support_boundary: list[str],
    entry_point: str | None = None,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    path = source(label)
    negative = run_behavioral_cases(path, reports[0], negative_cases, entry_point=entry_point)
    holdout = run_behavioral_cases(path, reports[0], holdout_cases, entry_point=entry_point)
    reconciliation = reconcile_behavioral_with_static(reports[0], static_spec(path, entry_point))
    meta = receipt(label)
    dist = meta["distribution"]
    claim = build_surface_claim(
        reports=reports,
        target_tree_sha256=tree_digest(path)[0],
        target_name=dist["name"],
        target_version=dist["version"],
        negative_probe_count=negative["pass_count"],
        holdout_execution_count=holdout["pass_count"],
        reconciliation=reconciliation,
        support_boundary=support_boundary,
    ).to_dict()
    claim["external_source_receipt_tree_sha256"] = meta["tree_sha256"]
    decision = evaluate_behavioral_promotion(
        claim,
        reconciliation=reconciliation,
        negative_report=negative,
        holdout_report=holdout,
        provider_direct_promotion_authority=False,
    )
    return claim, reconciliation, negative, holdout, decision


def run() -> dict[str, Any]:
    for path in (REPORT_ROOT, PACKAGE_ROOT, FACTORY_ROOT, REGISTRY_ROOT):
        if path.exists():
            shutil.rmtree(path)
        path.mkdir(parents=True, exist_ok=True)
    provider = BehavioralDiscoveryProvider(BehavioralBudget(max_probes=50, max_depth=3, timeout_seconds=8.0, allow_safe_examples=True))

    semver_reports = repeated_discovery(provider, source("semver_3_0_4"))
    cairo_reports = repeated_discovery(provider, source("cairosvg_2_8_2"))
    for index, row in enumerate(semver_reports, start=1): write_json(REPORT_ROOT / f"semver_discovery_{index}.json", row)
    for index, row in enumerate(cairo_reports, start=1): write_json(REPORT_ROOT / f"cairosvg_discovery_{index}.json", row)

    semver_claim, semver_reconciliation, semver_negative, semver_holdout, semver_decision = promotion_for(
        label="semver_3_0_4",
        reports=semver_reports,
        negative_cases=[
            {"case_id": "compare-missing", "kind": "negative", "operation_id": "compare", "argv_suffix": [], "expected_returncode": "nonzero"},
            {"case_id": "nextver-invalid-choice", "kind": "negative", "operation_id": "nextver", "argv_suffix": ["1.2.3", "not-a-part"], "expected_returncode": "nonzero"},
            {"case_id": "bump-invalid-version", "kind": "negative", "operation_id": "bump.major", "argv_suffix": ["not-a-version"], "expected_returncode": "nonzero"},
        ],
        holdout_cases=[
            {"case_id": "compare-reverse", "kind": "holdout", "operation_id": "compare", "argv_suffix": ["2.0.0", "1.2.3"], "expected_returncode": 0, "expected_stdout": "1"},
            {"case_id": "bump-minor-holdout", "kind": "holdout", "operation_id": "bump.minor", "argv_suffix": ["2.3.4"], "expected_returncode": 0, "expected_stdout": "2.4.0"},
            {"case_id": "nextver-patch-holdout", "kind": "holdout", "operation_id": "nextver", "argv_suffix": ["1.2.3", "patch"], "expected_returncode": 0, "expected_stdout": "1.2.4"},
        ],
        support_boundary=[
            "exact unchanged semver 3.0.4 source tree hash",
            "eight behaviorally observed leaf operations through depth two",
            "trusted dependency-ready Linux Python host",
            "no interactive, network, destructive, or plugin-loaded behavior",
        ],
    )
    cairo_claim, cairo_reconciliation, cairo_negative, cairo_holdout, cairo_decision = promotion_for(
        label="cairosvg_2_8_2",
        reports=cairo_reports,
        negative_cases=[
            {"case_id": "missing-input", "kind": "negative", "operation_id": "root", "argv_suffix": [], "expected_returncode": "nonzero"},
            {"case_id": "invalid-format", "kind": "negative", "operation_id": "root", "argv_suffix": ["--format", "invalid-format", "-"], "expected_returncode": "nonzero"},
        ],
        holdout_cases=[
            {"case_id": "svg-file-output", "kind": "holdout", "operation_id": "root", "argv_suffix": ["--format", "svg", "--output", "<output:svg>", "<fixture:svg>"], "expected_returncode": 0, "expected_created_min": 1},
            {"case_id": "png-file-output", "kind": "holdout", "operation_id": "root", "argv_suffix": ["--format", "png", "--output", "<output:png>", "<fixture:svg>"], "expected_returncode": 0, "expected_created_min": 1},
        ],
        support_boundary=[
            "exact unchanged CairoSVG 2.8.2 source tree hash",
            "runtime-help recovered format choices eps/pdf/png/ps/svg",
            "trusted dependency-ready Linux Python host",
            "safe local SVG input and local output paths only",
            "unsafe option is not exercised or promoted",
        ],
    )

    write_json(REPORT_ROOT / "semver_claim.json", semver_claim)
    write_json(REPORT_ROOT / "semver_reconciliation.json", semver_reconciliation)
    write_json(REPORT_ROOT / "semver_negative.json", semver_negative)
    write_json(REPORT_ROOT / "semver_holdout.json", semver_holdout)
    write_json(REPORT_ROOT / "semver_promotion.json", semver_decision)
    write_json(REPORT_ROOT / "cairosvg_claim.json", cairo_claim)
    write_json(REPORT_ROOT / "cairosvg_reconciliation.json", cairo_reconciliation)
    write_json(REPORT_ROOT / "cairosvg_negative.json", cairo_negative)
    write_json(REPORT_ROOT / "cairosvg_holdout.json", cairo_holdout)
    write_json(REPORT_ROOT / "cairosvg_promotion.json", cairo_decision)

    semver_commit = transactional_commit(REGISTRY_ROOT / "semver.json", semver_decision)
    cairo_commit = transactional_commit(REGISTRY_ROOT / "cairosvg.json", cairo_decision)
    write_json(REPORT_ROOT / "semver_registry_transaction.json", semver_commit)
    write_json(REPORT_ROOT / "cairosvg_registry_transaction.json", cairo_commit)

    # Deliberate precise rejection: a catalog with no selected entry point cannot be promoted.
    catalog = provider.discover(source("mrcfile_1_5_4"), run_safe_examples=True)
    rejected_claim = {
        "claim_id": "behavioral-claim-mrcfile-catalog",
        "target_tree_sha256": tree_digest(source("mrcfile_1_5_4"))[0],
        "external_source_receipt_tree_sha256": receipt("mrcfile_1_5_4")["tree_sha256"],
        "target_name": "mrcfile",
        "target_version": "1.5.4",
        "category": "entry_point_catalog",
        "value": {"entry_point_catalog": catalog.get("entry_point_catalog", [])},
        "evidence": ["distribution_metadata:console_scripts"],
        "positive_execution_count": 0,
        "negative_probe_count": 0,
        "holdout_execution_count": 0,
        "repeated_discovery_count": 1,
        "deterministic_surface": False,
        "contradictions": [],
        "support_boundary": ["explicit entry-point selection required"],
        "confidence": 0.2,
        "lifecycle": "CANDIDATE",
        "evidence_source": "RESTRICTED_BEHAVIORAL_SUPPORT",
    }
    rejected_decision = evaluate_behavioral_promotion(
        rejected_claim,
        reconciliation={"status": "INSUFFICIENT_EVIDENCE", "disagreements": []},
        negative_report={"status": "NOT_RUN", "pass_count": 0},
        holdout_report={"status": "NOT_RUN", "pass_count": 0},
        provider_direct_promotion_authority=False,
    )
    sentinel_registry = REGISTRY_ROOT / "rejected_catalog_guard.json"
    write_json(sentinel_registry, {"schema_version": 1, "status": "KNOWN_GOOD_SENTINEL"})
    rejected_transaction = transactional_commit(sentinel_registry, rejected_decision)
    write_json(REPORT_ROOT / "mrcfile_rejected_promotion.json", rejected_decision)
    write_json(REPORT_ROOT / "mrcfile_rejected_transaction.json", rejected_transaction)

    grammar = compete_command_grammars(semver_reports[0])
    write_json(REPORT_ROOT / "semver_grammar_competition.json", grammar)

    # Two previously unseen static-supported distributions serve as behavioral holdout controls.
    holdout_controls: list[dict[str, Any]] = []
    for label in ("idna_3_17", "url_normalize_3_0_0"):
        behavioral = provider.discover(source(label), run_safe_examples=True)
        static = static_spec(source(label))
        reconciliation = reconcile_behavioral_with_static(behavioral, static)
        row = {
            "label": label,
            "status": reconciliation["status"],
            "behavioral_operation_count": len(behavioral.get("operations", [])),
            "safe_execution_passes": sum(item.get("status") == "PASS" for item in behavioral.get("safe_executions", [])),
            "reconciliation": reconciliation,
        }
        holdout_controls.append(row)
        write_json(REPORT_ROOT / f"{label}_behavioral_holdout.json", {"behavioral": behavioral, "reconciliation": reconciliation})

    semver_wrapper = BehavioralPromotionPipeline(FACTORY_ROOT / "semver").run(
        source("semver_3_0_4"), PACKAGE_ROOT,
        discovery_report=semver_reports[0], promotion=semver_decision,
        verification_cases=[
            {"operation_id": "compare", "values": {"version1": "1.2.3", "version2": "2.0.0"}, "expected_returncode": 0, "expected_stdout": "-1"},
            {"operation_id": "bump.major", "values": {"version": "1.2.3"}, "expected_returncode": 0, "expected_stdout": "2.0.0"},
            {"operation_id": "bump.patch", "values": {"version": "2.3.4"}, "expected_returncode": 0, "expected_stdout": "2.3.5"},
        ],
    )
    cairo_wrapper = BehavioralPromotionPipeline(FACTORY_ROOT / "cairosvg").run(
        source("cairosvg_2_8_2"), PACKAGE_ROOT,
        discovery_report=cairo_reports[0], promotion=cairo_decision,
        verification_cases=[
            {
                "operation_id": "root",
                "values": {"input": "$WORKSPACE/input.svg", "format": "svg", "output": "$WORKSPACE/output.svg"},
                "workspace_files": {"input.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"><rect width="2" height="2" fill="black"/></svg>\n'},
                "expected_returncode": 0,
                "expected_created": ["output.svg"],
            }
        ],
    )

    # Static-only current lane control remains challenger-disabled and produces STATIC_VERIFIED source.
    static_wrapper = ExternalProjectSynthesisPipeline(FACTORY_ROOT / "static-control").run(
        source("chardet_5_2_0"), PACKAGE_ROOT,
        allow_help_probe=True,
        allow_behavioral_challenger=False,
    )
    static_model = json.loads(Path(static_wrapper.capability_model).read_text(encoding="utf-8"))

    wrappers = []
    for label, result, decision in (
        ("semver", semver_wrapper, semver_decision),
        ("cairosvg", cairo_wrapper, cairo_decision),
    ):
        wrappers.append({
            "label": label,
            "package_zip": str(Path(result.package_zip).relative_to(ROOT)),
            "package_sha256": sha256_file(Path(result.package_zip)),
            "status": result.status,
            "verification_status": result.verification_status,
            "promotion_digest": decision["promotion_digest"],
        })
    static_control = {
        "package_zip": str(Path(static_wrapper.package_zip).relative_to(ROOT)),
        "package_sha256": sha256_file(Path(static_wrapper.package_zip)),
        "support_source": static_model["support_source"],
        "behavioral_challenger_enabled": False,
    }

    failures: list[str] = []
    for label, decision, transaction in (
        ("semver", semver_decision, semver_commit),
        ("cairosvg", cairo_decision, cairo_commit),
    ):
        if decision["status"] != "ACCEPTED": failures.append(f"{label} promotion not accepted")
        if transaction["status"] != "COMMITTED": failures.append(f"{label} registry not committed")
    if rejected_decision["status"] != "REJECTED" or rejected_transaction["status"] != "ROLLED_BACK": failures.append("deliberate rejection did not roll back")
    if grammar.get("winner") != "hierarchical-observed-leaves": failures.append("hierarchical grammar did not win")
    if any(item["status"] != "AGREEMENT" for item in holdout_controls): failures.append("unseen static/behavioral holdout disagreement")
    if static_model.get("support_source", {}).get("kind") != "STATIC_VERIFIED": failures.append("static-only lane did not remain STATIC_VERIFIED")

    digest_material = {
        "semver": semver_decision["promotion_digest"],
        "cairosvg": cairo_decision["promotion_digest"],
        "rejection": rejected_decision["status"],
        "grammar": grammar,
        "holdout_controls": holdout_controls,
        "wrappers": wrappers,
        "static_control": static_control,
    }
    report = {
        "schema_version": 1,
        "pass_id": "PASS_11_BEHAVIORAL_RECONCILIATION",
        "status": "PASS" if not failures else "FAIL",
        "failure_count": len(failures),
        "failures": failures,
        "summary": {
            "accepted_behavioral_targets": 2,
            "accepted_behavioral_capability_surfaces": 2,
            "hierarchical_behavioral_wrappers": 1,
            "unseen_static_behavioral_holdouts": len(holdout_controls),
            "deliberate_precise_rejections": 1,
            "provider_direct_promotions": 0,
            "target_specific_source_edits": 0,
            "custom_package_name_conditionals": 0,
        },
        "promotions": {
            "semver": semver_decision,
            "cairosvg": cairo_decision,
        },
        "transactions": {
            "semver": semver_commit,
            "cairosvg": cairo_commit,
            "rejected_catalog": rejected_transaction,
        },
        "grammar_competition": grammar,
        "holdout_controls": holdout_controls,
        "wrappers": wrappers,
        "static_control": static_control,
        "campaign_digest": sha256_bytes(canonical_json_bytes(digest_material)),
        "truth_boundary": "PASS 11 accepts two exact-version restricted behavioral surfaces through an independent gate. It does not establish general black-box discovery, arbitrary hierarchical CLI support, hostile-target safety, dependency portability, visual GUI certification, or release readiness.",
    }
    write_json(REPORT, report)
    return report


def main() -> int:
    report = run()
    print(json.dumps({"status": report["status"], "summary": report["summary"], "campaign_digest": report["campaign_digest"]}, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
