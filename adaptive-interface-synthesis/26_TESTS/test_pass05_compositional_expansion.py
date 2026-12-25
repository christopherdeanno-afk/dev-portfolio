from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.argparse_ast import extract_argparse_spec
from adaptive_interface_synthesis.compositional_evolution import (
    CompositeFixture,
    ProbeCase,
    baseline_bundle,
    public_compositional_summary,
    run_compositional_campaign,
)
from adaptive_interface_synthesis.errors import UnsupportedProgram, VerificationError
from adaptive_interface_synthesis.pipeline import SynthesisPipeline

FIXTURES = ROOT / "26_TESTS" / "fixtures"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports" / "PASS_05_COMPOSITIONAL_CAMPAIGN.json"
REPLAY = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports" / "PASS_05_DETERMINISTIC_REPLAY.json"
EVIDENCE = ROOT / "23_EVIDENCE_AND_AUDIT" / "audit_reports" / "PASS_05_EVIDENCE.json"
CUSTOMER_ZIP = ROOT / "24_PACKAGING_AND_EXPORT" / "generated_packages" / "PASS_05_compositional_rule_expansion-adaptive-wrapper.zip"
PACKAGE_ROOT = ROOT / "28_EXPERIMENTS" / "pass05_compositional_workspace" / "generated_wrappers" / "train-append-path" / "append_path_fixture-adaptive-wrapper"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("pass05_generated_adapter", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Pass05CompositionalExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = read_json(REPORT)
        cls.replay = read_json(REPLAY)
        cls.evidence = read_json(EVIDENCE)

    def test_append_action_is_discovered_as_repeatable_control(self) -> None:
        parser = extract_argparse_spec(FIXTURES / "append_path_fixture.py")
        include = next(argument for argument in parser.arguments if argument.name == "include")
        self.assertEqual(include.action, "append")
        self.assertEqual(include.control, "repeatable_text")
        self.assertEqual(include.emit_policy, "emit_repeated_flag_for_each_value")
        self.assertEqual(include.default, [])

    def test_append_adapter_repeats_flag_once_per_value(self) -> None:
        model = read_json(PACKAGE_ROOT / "application" / "capability_model" / "capability_model.json")
        adapter = load_module(PACKAGE_ROOT / "application" / "generated_adapter" / "adapter.py")
        program = next((PACKAGE_ROOT / "application" / "original_program").glob("*.py"))
        argv = adapter.build_argv(model, {"input": str(program), "include": ["alpha", "beta"], "format": "json"}, program)
        self.assertEqual(argv.count("--include"), 2)
        self.assertLess(argv.index("alpha"), argv.index("beta"))

    def test_append_path_wrapper_executes_successfully(self) -> None:
        model = read_json(PACKAGE_ROOT / "application" / "capability_model" / "capability_model.json")
        adapter = load_module(PACKAGE_ROOT / "application" / "generated_adapter" / "adapter.py")
        program = next((PACKAGE_ROOT / "application" / "original_program").glob("*.py"))
        result = adapter.run_program(model, {"input": str(program), "include": ["alpha", "beta"], "format": "json"}, program, 10)
        self.assertEqual(result["returncode"], 0)
        self.assertIn('"includes": ["alpha", "beta"]', result["stdout"])

    def test_unsupported_extend_action_still_fails_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            extract_argparse_spec(FIXTURES / "unsupported_custom_action_fixture.py")

    def test_campaign_grew_population_and_generation_depth(self) -> None:
        population = self.report["population"]
        self.assertEqual(population["generated_candidate_count"], 57)
        self.assertEqual(population["structurally_unique_candidate_count"], 57)
        self.assertGreaterEqual(population["behaviorally_unique_count"], 25)
        self.assertEqual(population["generation_count_excluding_seed"], 4)
        self.assertGreaterEqual(population["mutation_family_count"], 17)

    def test_each_generation_acquires_a_real_guard(self) -> None:
        winners = [item["winner_family"] for item in self.report["generations"]]
        self.assertEqual(winners, ["verified_parent", "module_boundary", "invalid_oracle_guard", "metamorphic_oracle_guard", "promotion_guard_v2"])
        self.assertEqual(self.report["accepted_rule_bundle"]["generation"], 4)

    def test_probe_protocol_covers_exact_invalid_and_metamorphic_oracles(self) -> None:
        protocol = self.report["probe_protocol"]
        self.assertEqual(protocol["kinds"], ["exact", "invalid", "metamorphic"])
        for split in ("training", "holdout"):
            self.assertEqual(protocol[f"{split}_probe_counts"], protocol[f"{split}_probe_passes"])
            self.assertTrue(all(protocol[f"{split}_probe_counts"][kind] > 0 for kind in protocol["kinds"]))

    def test_training_selection_did_not_touch_holdouts(self) -> None:
        self.assertFalse(self.report["training_selection"]["selection_used_holdout_data"])
        self.assertTrue(self.report["corpus"]["holdout_first_touched_after_training_selection"])
        self.assertEqual(len(self.report["corpus"]["training_fixture_ids"]), 5)
        self.assertEqual(len(self.report["corpus"]["holdout_fixture_ids"]), 3)

    def test_crossover_candidates_have_two_parents(self) -> None:
        crossover_rows = [row for row in self.report["lineage"] if row["mutation_family"].startswith("crossover:")]
        self.assertGreaterEqual(len(crossover_rows), 12)
        self.assertTrue(all(len(row["parent_rule_ids"]) == 2 for row in crossover_rows))

    def test_pareto_frontier_retains_each_safe_refinement_stage(self) -> None:
        frontier = set(self.report["pareto_frontier_rule_ids"])
        generation_winners = {item["winner_rule_id"] for item in self.report["generations"]}
        self.assertTrue(generation_winners.issubset(frontier))
        self.assertIn(self.report["accepted_rule_bundle"]["rule_id"], frontier)

    def test_counterexamples_cover_all_probe_classes(self) -> None:
        kinds = {item["probe_kind"] for item in self.report["retained_counterexamples"]}
        self.assertEqual(kinds, {"exact", "invalid", "metamorphic"})
        self.assertEqual(self.report["counterexamples"]["count"], len(self.report["retained_counterexamples"]))
        self.assertGreater(self.report["counterexamples"]["count"], 300)

    def test_transactional_promotion_restores_and_commits(self) -> None:
        promotion = self.report["promotion_and_rollback"]
        self.assertEqual(promotion["status"], "PASS")
        self.assertTrue(promotion["rollback_restored_exactly"])
        self.assertTrue(promotion["promotion_committed"])
        self.assertEqual(promotion["accepted_rule_id"], self.report["accepted_rule_bundle"]["rule_id"])

    def test_deterministic_replay_reproduces_digest_and_winner(self) -> None:
        self.assertEqual(self.replay["status"], "PASS")
        self.assertEqual(self.replay["first_campaign_digest"], self.replay["replay_campaign_digest"])
        self.assertEqual(self.replay["first_accepted_rule_id"], self.replay["replay_accepted_rule_id"])

    def test_accepted_bundle_is_embedded_and_runtime_enforced(self) -> None:
        model = read_json(PACKAGE_ROOT / "application" / "capability_model" / "capability_model.json")
        embedded = read_json(PACKAGE_ROOT / "application" / "verified_rules" / "accepted_rule_bundle.json")
        self.assertEqual(embedded["status"], "ACCEPTED")
        self.assertEqual(model["verified_rule_bundle"], embedded)
        adapter = load_module(PACKAGE_ROOT / "application" / "generated_adapter" / "adapter.py")
        tampered = json.loads(json.dumps(model))
        tampered["verified_rule_bundle"]["policy"]["append_policy"] = "collapse_values"
        program = next((PACKAGE_ROOT / "application" / "original_program").glob("*.py"))
        with self.assertRaises(adapter.AdapterInputError):
            adapter.build_argv(tampered, {"input": str(program), "include": ["one"]}, program)

    def test_customer_zip_contains_accepted_bundle_but_no_internal_population(self) -> None:
        with zipfile.ZipFile(CUSTOMER_ZIP) as archive:
            names = archive.namelist()
            self.assertTrue(any(name.endswith("accepted_rule_bundle.json") for name in names))
            combined = "\n".join(archive.read(name).decode("utf-8", errors="ignore") for name in names if not name.endswith("/"))
        self.assertNotIn('"candidate_evaluations":', combined)
        self.assertNotIn('"retained_counterexamples":', combined)
        self.assertNotIn('"lineage": [', combined)
        self.assertNotIn('"pareto_frontier_rule_ids":', combined)
        self.assertNotIn('"snapshot_sha256":', combined)

    def test_public_summary_is_sanitized(self) -> None:
        summary = public_compositional_summary(self.report)
        serialized = json.dumps(summary, sort_keys=True)
        self.assertEqual(summary["status"], "PASS")
        self.assertEqual(summary["accepted_generation"], 4)
        for forbidden in ("candidate_evaluations", "retained_counterexamples", "snapshot_sha256"):
            self.assertNotIn(forbidden, summary)
            self.assertNotIn(f'"{forbidden}":', serialized)

    def test_pass05_version_and_boundary_are_in_generated_package(self) -> None:
        model = read_json(PACKAGE_ROOT / "application" / "capability_model" / "capability_model.json")
        self.assertEqual((PACKAGE_ROOT / "VERSION").read_text(encoding="utf-8").strip(), "0.5.0-dev5")
        self.assertEqual(model["model_version"], "0.5.0-dev5")
        self.assertEqual(model["safety"]["input_boundary"], "trusted_single_file_python_argparse_pass05")
        completed = subprocess.run(
            [sys.executable, "-m", "adaptive_interface_synthesis", "--help"],
            cwd=ROOT,
            env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": "src"},
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("evolve-composite", completed.stdout)

    def test_campaign_fails_fast_without_required_corpus_split(self) -> None:
        bundle = baseline_bundle()
        self.assertEqual(bundle.generation, 0)
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(VerificationError):
                run_compositional_campaign([], registry_path=Path(temp) / "registry.json")

    def test_retained_campaign_verifier_passes(self) -> None:
        completed = subprocess.run(
            [sys.executable, "tools/pass05_campaign.py", "--verify-existing"],
            cwd=ROOT,
            env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": "src"},
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("PASS", completed.stdout)


if __name__ == "__main__":
    unittest.main()
