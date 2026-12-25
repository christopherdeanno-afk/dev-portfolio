#!/usr/bin/env python3
"""Build and retain the bounded PASS 04 evolutionary-rule campaign."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.evolution import (
    EvolutionFixture,
    public_evolution_summary,
    run_evolution_campaign,
    write_campaign_artifacts,
)
from adaptive_interface_synthesis.packaging import CustomerPackageBuilder
from adaptive_interface_synthesis.pipeline import SynthesisPipeline
from adaptive_interface_synthesis.util import sha256_file, write_json

FIXTURES = ROOT / "26_TESTS" / "fixtures"
WORK = ROOT / "28_EXPERIMENTS" / "pass04_evolution_workspace"
GENERATED = ROOT / "24_PACKAGING_AND_EXPORT" / "generated_packages"
AUDIT = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports"
REGISTRY = ROOT / "09_RULE_VALIDATION_AND_SELECTION" / "verified_rule_sets" / "pass04_active_rules.json"
FINAL_ZIP = GENERATED / "PASS_04_evolutionary_rule_engine-adaptive-wrapper.zip"

DEFINITIONS = [
    ("train-simple", "simple_argparse_fixture.py", {"text": "architecture", "mode": "reverse", "repeat": 2, "prefix": "AIS:", "uppercase": True, "tag": 2}, "TAG:TAG:AIS:ERUTCETIHCRA\nTAG:TAG:AIS:ERUTCETIHCRA", "training"),
    ("train-grouped", "grouped_mutex_fixture.py", {"text": "architecture", "file": "", "format": "json", "repeat": 1, "uppercase": True, "prefix": "AIS:"}, '{"value": "AIS:ARCHITECTURE"}', "training"),
    ("train-fixed", "fixed_nargs_fixture.py", {"point": [1.5, 2.5], "labels": ["x", "y"]}, "POINT:1.5,2.5 LABELS:x|y", "training"),
    ("train-defaults", "defaults_and_required_fixture.py", {"items": ["a", "b"], "name": "demo", "limit": 3, "quiet": False, "cache": True}, "demo:3:True:a,b", "training"),
    ("holdout-choice-boolean", "holdout_choice_boolean_fixture.py", {"text": "architecture", "style": "title", "copies": 2, "loud": True}, "ARCHITECTURE!\nARCHITECTURE!", "holdout"),
    ("holdout-mutex-nargs", "holdout_mutex_nargs_fixture.py", {"text": "architecture", "number": None, "coords": [3, 7], "json": True}, '{"coords": [3, 7], "source": "architecture"}', "holdout"),
]


def build_corpus() -> tuple[list[EvolutionFixture], dict[str, object]]:
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    outputs = WORK / "generated_wrappers"
    project = WORK / "factory_state"
    corpus: list[EvolutionFixture] = []
    results: dict[str, object] = {}
    for fixture_id, filename, values, expected, split in DEFINITIONS:
        result = SynthesisPipeline(project).run(FIXTURES / filename, outputs / fixture_id)
        results[fixture_id] = result
        corpus.append(EvolutionFixture(fixture_id, result.package_directory, values, expected, split))
    return corpus, results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    if args.verify_existing:
        required = [
            AUDIT / "PASS_04_EVOLUTION_CAMPAIGN.json",
            AUDIT / "PASS_04_DETERMINISTIC_REPLAY.json",
            AUDIT / "PASS_04_EVIDENCE.json",
            FINAL_ZIP,
            REGISTRY,
        ]
        missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
        if missing:
            print("PASS 04 CAMPAIGN ARTIFACTS: FAIL")
            for item in missing:
                print(f"- missing {item}")
            return 1
        evidence = json.loads((AUDIT / "PASS_04_EVIDENCE.json").read_text(encoding="utf-8"))
        ok = evidence.get("status") == "PASS" and sha256_file(FINAL_ZIP) == evidence.get("retained_artifacts", {}).get("customer_zip_sha256")
        print(f"PASS 04 CAMPAIGN ARTIFACTS: {'PASS' if ok else 'FAIL'}")
        return 0 if ok else 1

    corpus, results = build_corpus()
    report = run_evolution_campaign(corpus, registry_path=REGISTRY)
    paths = write_campaign_artifacts(report, ROOT)

    replay_registry = WORK / "replay_registry.json"
    replay = run_evolution_campaign(corpus, registry_path=replay_registry)
    replay_pass = replay["campaign_digest"] == report["campaign_digest"] and replay["accepted_rule"]["rule_id"] == report["accepted_rule"]["rule_id"]
    replay_report = {
        "schema_version": 1,
        "status": "PASS" if replay_pass else "FAIL",
        "first_campaign_digest": report["campaign_digest"],
        "replay_campaign_digest": replay["campaign_digest"],
        "first_accepted_rule_id": report["accepted_rule"]["rule_id"],
        "replay_accepted_rule_id": replay["accepted_rule"]["rule_id"],
        "fresh_replay_performed": True,
        "truth_boundary": "Deterministic replay covers the retained trusted six-fixture PASS 04 corpus only.",
    }
    write_json(AUDIT / "PASS_04_DETERMINISTIC_REPLAY.json", replay_report)
    if not replay_pass:
        raise SystemExit("PASS 04 deterministic replay failed")

    representative = results["train-simple"]
    package_root = representative.package_directory
    summary = public_evolution_summary(report)
    CustomerPackageBuilder.record_evolution_summary(package_root, summary)
    acceptance_path = package_root / "verification" / "package_acceptance.json"
    acceptance = json.loads(acceptance_path.read_text(encoding="utf-8"))
    acceptance["evolution_campaign"] = summary
    acceptance["customer_boundary"] = "accepted verified rules and sanitized receipts only; no populations, counterexamples, raw failures, lineage, or fitness internals"
    write_json(acceptance_path, acceptance)
    GENERATED.mkdir(parents=True, exist_ok=True)
    CustomerPackageBuilder(GENERATED).finalize(package_root, FINAL_ZIP)

    evidence = {
        "schema_version": 1,
        "pass_id": "PASS_04_BOUNDED_EVOLUTIONARY_RULE_ENGINE",
        "status": "PASS",
        "campaign_digest": report["campaign_digest"],
        "accepted_rule_id": report["accepted_rule"]["rule_id"],
        "demonstration": {
            "training_fixture_count": 4,
            "holdout_fixture_count": 2,
            "generated_candidate_count": report["population"]["generated_candidate_count"],
            "structurally_unique_candidate_count": report["population"]["structurally_unique_candidate_count"],
            "mutation_family_count": report["population"]["mutation_family_count"],
            "generation_count": report["population"]["generation_count_excluding_seed"],
            "fresh_target_execution_count": report["budgets"]["observed_target_executions"],
            "candidate_fixture_evaluation_count": report["budgets"]["candidate_fixture_evaluations"],
            "counterexample_count": report["counterexamples"]["count"],
            "holdout_status": report["holdout_verification"]["status"],
            "deterministic_replay": replay_pass,
            "rollback_restored_snapshot": report["promotion_and_rollback"]["failed_promotion_probe"]["snapshot_restored_exactly"],
            "promotion_committed": report["promotion_and_rollback"]["accepted_promotion"]["committed"],
            "customer_package_file_count": sum(1 for path in package_root.rglob("*") if path.is_file()),
        },
        "retained_artifacts": {
            "customer_zip": str(FINAL_ZIP.relative_to(ROOT)),
            "customer_zip_sha256": sha256_file(FINAL_ZIP),
            "campaign_report": str(paths["campaign"].relative_to(ROOT)),
            "lineage_report": str(paths["lineage"].relative_to(ROOT)),
            "counterexample_corpus": str(paths["counterexamples"].relative_to(ROOT)),
            "promotion_report": str(paths["promotion"].relative_to(ROOT)),
            "active_rule_registry": str(REGISTRY.relative_to(ROOT)),
            "deterministic_replay_report": "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_04_DETERMINISTIC_REPLAY.json",
        },
        "verified_claim": "Within the retained trusted static argparse corpus, structured if/then rule genomes were evolved over three bounded generations, selected using training evidence without holdout access, verified on two untouched holdouts, replayed deterministically, and promoted transactionally with exact rollback proof.",
        "not_claimed": [
            "General autonomous repair",
            "Arbitrary GUI evolution",
            "Arbitrary Python or argparse support",
            "Untrusted or hostile-program safety",
            "Sandboxing",
            "Visual GUI verification",
            "Cross-platform support",
            "Release readiness",
        ],
    }
    write_json(AUDIT / "PASS_04_EVIDENCE.json", evidence)
    print("PASS 04 RETAINED CAMPAIGN: PASS")
    print(f"Campaign digest: {report['campaign_digest']}")
    print(f"Accepted rule: {report['accepted_rule']['rule_id']}")
    print(f"Customer ZIP: {FINAL_ZIP.relative_to(ROOT)}")
    print(f"Customer ZIP SHA-256: {evidence['retained_artifacts']['customer_zip_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
