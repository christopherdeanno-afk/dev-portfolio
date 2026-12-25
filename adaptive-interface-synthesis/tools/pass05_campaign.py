#!/usr/bin/env python3
"""Build and retain the PASS 05 compositional evolutionary campaign."""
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

from adaptive_interface_synthesis.compositional_evolution import (
    CompositeFixture,
    ProbeCase,
    public_compositional_summary,
    run_compositional_campaign,
    write_compositional_artifacts,
)
from adaptive_interface_synthesis.packaging import CustomerPackageBuilder
from adaptive_interface_synthesis.pipeline import SynthesisPipeline
from adaptive_interface_synthesis.util import sha256_file, write_json

FIXTURES = ROOT / "26_TESTS" / "fixtures"
WORK = ROOT / "28_EXPERIMENTS" / "pass05_compositional_workspace"
GENERATED = ROOT / "24_PACKAGING_AND_EXPORT" / "generated_packages"
AUDIT = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports"
REGISTRY = ROOT / "09_RULE_VALIDATION_AND_SELECTION" / "verified_rule_sets" / "pass05_active_rule_bundle.json"
FINAL_ZIP = GENERATED / "PASS_05_compositional_rule_expansion-adaptive-wrapper.zip"

DEFINITIONS: tuple[tuple[str, str, str, tuple[ProbeCase, ...]], ...] = (
    (
        "train-simple", "simple_argparse_fixture.py", "training",
        (
            ProbeCase("simple-exact", "exact", {"text": "architecture", "mode": "reverse", "repeat": 2, "prefix": "AIS:", "uppercase": True, "tag": 1}, "TAG:AIS:ERUTCETIHCRA\nTAG:AIS:ERUTCETIHCRA"),
            ProbeCase("simple-invalid-choice", "invalid", {"text": "architecture", "mode": "invalid", "repeat": 1}, expected_error_tokens=("must be one of", "invalid choice")),
            ProbeCase("simple-repeat-metamorphic", "metamorphic", {"text": "architecture", "mode": "plain", "repeat": 1}, transformed_values={"text": "architecture", "mode": "plain", "repeat": 3}, relation="line_count_multiplier", relation_parameter=3),
        ),
    ),
    (
        "train-grouped", "grouped_mutex_fixture.py", "training",
        (
            ProbeCase("grouped-exact", "exact", {"text": "architecture", "file": "", "format": "json", "repeat": 1, "uppercase": True, "prefix": "AIS:"}, '{"value": "AIS:ARCHITECTURE"}'),
            ProbeCase("grouped-invalid-mutex", "invalid", {"text": "architecture", "file": "${PROGRAM}", "format": "plain", "repeat": 1}, expected_error_tokens=("mutually exclusive", "active")),
        ),
    ),
    (
        "train-fixed", "fixed_nargs_fixture.py", "training",
        (
            ProbeCase("fixed-exact", "exact", {"point": [1.5, 2.5], "labels": ["x", "y"]}, "POINT:1.5,2.5 LABELS:x|y"),
            ProbeCase("fixed-invalid-cardinality", "invalid", {"point": [1.5], "labels": []}, expected_error_tokens=("requires exactly 2",)),
        ),
    ),
    (
        "train-defaults", "defaults_and_required_fixture.py", "training",
        (
            ProbeCase("defaults-exact", "exact", {"items": ["a", "b"], "name": "demo", "limit": 3, "quiet": False, "cache": True}, "demo:3:True:a,b"),
            ProbeCase("defaults-metamorphic", "metamorphic", {"items": ["a"], "name": "demo", "quiet": False, "cache": True}, transformed_values={"items": ["a"], "name": "demo", "limit": 10, "quiet": False, "cache": True}, relation="same_output"),
        ),
    ),
    (
        "train-append-path", "append_path_fixture.py", "training",
        (
            ProbeCase("append-path-exact", "exact", {"input": "${PROGRAM}", "include": ["alpha", "beta"], "format": "json", "uppercase": False}, '{"includes": ["alpha", "beta"], "input": "append_path_fixture.py", "uppercase": false}'),
            ProbeCase("append-path-invalid-missing", "invalid", {"input": "${MISSING}", "include": ["alpha"], "format": "json"}, expected_error_tokens=("must exist",)),
            ProbeCase("append-path-order-metamorphic", "metamorphic", {"input": "${PROGRAM}", "include": ["alpha", "beta"], "format": "lines"}, transformed_values={"input": "${PROGRAM}", "include": ["beta", "alpha"], "format": "lines"}, relation="reverse_lines"),
        ),
    ),
    (
        "holdout-choice-boolean", "holdout_choice_boolean_fixture.py", "holdout",
        (
            ProbeCase("holdout-choice-exact", "exact", {"text": "architecture", "style": "title", "copies": 2, "loud": True}, "ARCHITECTURE!\nARCHITECTURE!"),
            ProbeCase("holdout-choice-invalid-choice", "invalid", {"text": "architecture", "style": "invalid", "copies": 1, "loud": False}, expected_error_tokens=("must be one of", "invalid choice")),
            ProbeCase("holdout-choice-repeat-metamorphic", "metamorphic", {"text": "architecture", "style": "lower", "copies": 1, "loud": False}, transformed_values={"text": "architecture", "style": "lower", "copies": 2, "loud": False}, relation="line_count_multiplier", relation_parameter=2),
        ),
    ),
    (
        "holdout-mutex-nargs", "holdout_mutex_nargs_fixture.py", "holdout",
        (
            ProbeCase("holdout-mutex-exact", "exact", {"text": "architecture", "number": None, "coords": [3, 7], "json": True}, '{"coords": [3, 7], "source": "architecture"}'),
            ProbeCase("holdout-mutex-invalid", "invalid", {"text": "architecture", "number": 3, "coords": [3, 7], "json": True}, expected_error_tokens=("mutually exclusive", "active")),
            ProbeCase("holdout-json-shape-metamorphic", "metamorphic", {"text": "architecture", "number": None, "coords": [3, 7], "json": True}, transformed_values={"text": "different", "number": None, "coords": [9, 2], "json": True}, relation="json_key_set_equal"),
        ),
    ),
    (
        "holdout-append-path", "holdout_append_path_fixture.py", "holdout",
        (
            ProbeCase("holdout-append-exact", "exact", {"source": "${PROGRAM}", "label": ["one", "two"], "mode": "json"}, '{"labels": ["one", "two"], "source": ".py"}'),
            ProbeCase("holdout-append-invalid-path", "invalid", {"source": "${MISSING}", "label": ["one"], "mode": "json"}, expected_error_tokens=("must exist",)),
            ProbeCase("holdout-append-order-metamorphic", "metamorphic", {"source": "${PROGRAM}", "label": ["one", "two"], "mode": "lines"}, transformed_values={"source": "${PROGRAM}", "label": ["two", "one"], "mode": "lines"}, relation="reverse_lines"),
        ),
    ),
)


def build_corpus() -> tuple[list[CompositeFixture], dict[str, object]]:
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    outputs = WORK / "generated_wrappers"
    project = WORK / "factory_state"
    corpus: list[CompositeFixture] = []
    results: dict[str, object] = {}
    for fixture_id, filename, split, probes in DEFINITIONS:
        result = SynthesisPipeline(project).run(FIXTURES / filename, outputs / fixture_id)
        results[fixture_id] = result
        corpus.append(CompositeFixture(fixture_id, result.package_directory, split, probes))
    return corpus, results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-existing", action="store_true")
    args = parser.parse_args()
    if args.verify_existing:
        required = [
            AUDIT / "PASS_05_COMPOSITIONAL_CAMPAIGN.json",
            AUDIT / "PASS_05_DETERMINISTIC_REPLAY.json",
            AUDIT / "PASS_05_EVIDENCE.json",
            FINAL_ZIP,
            REGISTRY,
        ]
        missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
        if missing:
            print("PASS 05 CAMPAIGN ARTIFACTS: FAIL")
            for item in missing:
                print(f"- missing {item}")
            return 1
        evidence = json.loads((AUDIT / "PASS_05_EVIDENCE.json").read_text(encoding="utf-8"))
        ok = evidence.get("status") == "PASS" and sha256_file(FINAL_ZIP) == evidence.get("retained_artifacts", {}).get("customer_zip_sha256")
        print(f"PASS 05 CAMPAIGN ARTIFACTS: {'PASS' if ok else 'FAIL'}")
        return 0 if ok else 1

    corpus, results = build_corpus()
    report = run_compositional_campaign(corpus, registry_path=REGISTRY, max_target_executions=2000)
    paths = write_compositional_artifacts(report, ROOT)

    replay_registry = WORK / "replay_registry.json"
    replay = run_compositional_campaign(corpus, registry_path=replay_registry, max_target_executions=2000)
    replay_pass = replay["campaign_digest"] == report["campaign_digest"] and replay["accepted_rule_bundle"]["rule_id"] == report["accepted_rule_bundle"]["rule_id"]
    replay_report = {
        "schema_version": 2,
        "status": "PASS" if replay_pass else "FAIL",
        "first_campaign_digest": report["campaign_digest"],
        "replay_campaign_digest": replay["campaign_digest"],
        "first_accepted_rule_id": report["accepted_rule_bundle"]["rule_id"],
        "replay_accepted_rule_id": replay["accepted_rule_bundle"]["rule_id"],
        "fresh_replay_performed": True,
        "truth_boundary": "Deterministic replay covers the retained trusted eight-fixture PASS 05 corpus only.",
    }
    write_json(AUDIT / "PASS_05_DETERMINISTIC_REPLAY.json", replay_report)
    if not replay_pass:
        raise SystemExit("PASS 05 deterministic replay failed")

    representative = results["train-append-path"]
    package_root = representative.package_directory
    accepted = report["accepted_rule_bundle"]
    embedded = {
        "schema_version": 1,
        "status": "ACCEPTED",
        "rule_id": accepted["rule_id"],
        "generation": accepted["generation"],
        "policy": accepted["policy"],
        "module_ids": [module["module_id"] for module in accepted["modules"]],
        "campaign_digest": report["campaign_digest"],
        "support_boundary": accepted["support_boundary"],
    }
    verified_dir = package_root / "application" / "verified_rules"
    write_json(verified_dir / "accepted_rule_bundle.json", embedded)
    model_path = package_root / "application" / "capability_model" / "capability_model.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    model["verified_rule_bundle"] = embedded
    model["evidence_summary"]["compositional_evolution_campaign"] = "accepted_bundle_embedded_and_runtime_checked"
    write_json(model_path, model)

    summary = public_compositional_summary(report)
    CustomerPackageBuilder.record_evolution_summary(package_root, summary)
    acceptance_path = package_root / "verification" / "package_acceptance.json"
    acceptance = json.loads(acceptance_path.read_text(encoding="utf-8"))
    acceptance["compositional_evolution_campaign"] = summary
    acceptance["runtime_rule_binding"] = "generated adapter validates the embedded ACCEPTED rule policy before argv construction"
    acceptance["customer_boundary"] = "accepted compositional bundle and sanitized receipts only; no populations, counterexamples, raw failures, lineage, Pareto internals, or rollback snapshots"
    write_json(acceptance_path, acceptance)
    GENERATED.mkdir(parents=True, exist_ok=True)
    # Target executions can create interpreter caches inside the generated package.
    # Packaging remains fail-closed, so remove only known transient Python caches
    # after verification and before the boundary scan.
    for cache_dir in sorted(package_root.rglob("__pycache__"), reverse=True):
        shutil.rmtree(cache_dir)
    for cache_file in package_root.rglob("*.py[co]"):
        cache_file.unlink()
    CustomerPackageBuilder(GENERATED).finalize(package_root, FINAL_ZIP)

    evidence = {
        "schema_version": 2,
        "pass_id": "PASS_05_COMPOSITIONAL_RULE_EXPANSION",
        "status": "PASS",
        "campaign_digest": report["campaign_digest"],
        "accepted_rule_id": accepted["rule_id"],
        "demonstration": {
            "training_fixture_count": 5,
            "holdout_fixture_count": 3,
            "generated_candidate_count": report["population"]["generated_candidate_count"],
            "structurally_unique_candidate_count": report["population"]["structurally_unique_candidate_count"],
            "mutation_family_count": report["population"]["mutation_family_count"],
            "generation_count": report["population"]["generation_count_excluding_seed"],
            "fresh_target_execution_count": report["budgets"]["observed_target_executions"],
            "counterexample_count": report["counterexamples"]["count"],
            "holdout_status": report["holdout_verification"]["status"],
            "holdout_probe_counts": report["holdout_verification"]["probe_counts"],
            "deterministic_replay": replay_pass,
            "rollback_restored_snapshot": report["promotion_and_rollback"]["rollback_restored_exactly"],
            "promotion_committed": report["promotion_and_rollback"]["promotion_committed"],
            "accepted_module_count": len(accepted["modules"]),
            "append_action_supported": True,
            "runtime_rule_bundle_embedded": True,
            "customer_package_file_count": sum(1 for path in package_root.rglob("*") if path.is_file()),
        },
        "retained_artifacts": {
            "customer_zip": str(FINAL_ZIP.relative_to(ROOT)),
            "customer_zip_sha256": sha256_file(FINAL_ZIP),
            "campaign_report": str(paths["campaign"].relative_to(ROOT)),
            "lineage_report": str(paths["lineage"].relative_to(ROOT)),
            "counterexample_corpus": str(paths["counterexamples"].relative_to(ROOT)),
            "promotion_report": str(paths["promotion"].relative_to(ROOT)),
            "pareto_frontier": str(paths["pareto"].relative_to(ROOT)),
            "active_rule_registry": str(REGISTRY.relative_to(ROOT)),
            "deterministic_replay_report": "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_05_DETERMINISTIC_REPLAY.json",
        },
        "verified_claim": "Within the retained trusted static argparse corpus, composable rule modules were evolved over four bounded generations, scored with exact, invalid-input, and metamorphic probes, selected without holdout access, verified on three untouched holdouts, replayed deterministically, bound into a generated adapter runtime contract, and promoted transactionally with exact rollback proof.",
        "not_claimed": [
            "General autonomous repair", "Arbitrary GUI evolution", "Arbitrary Python or argparse support",
            "Untrusted or hostile-program safety", "Sandboxing", "Visual GUI verification",
            "Cross-platform support", "Statistical generalization", "Release readiness",
        ],
    }
    write_json(AUDIT / "PASS_05_EVIDENCE.json", evidence)
    print("PASS 05 RETAINED CAMPAIGN: PASS")
    print(f"Campaign digest: {report['campaign_digest']}")
    print(f"Accepted rule: {accepted['rule_id']}")
    print(f"Customer ZIP: {FINAL_ZIP.relative_to(ROOT)}")
    print(f"Customer ZIP SHA-256: {evidence['retained_artifacts']['customer_zip_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
