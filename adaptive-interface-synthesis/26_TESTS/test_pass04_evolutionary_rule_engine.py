from __future__ import annotations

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

from adaptive_interface_synthesis.errors import VerificationError
from adaptive_interface_synthesis.evolution import (
    EvolutionFixture,
    RuleGenome,
    baseline_rule,
    public_evolution_summary,
    run_evolution_campaign,
)
from adaptive_interface_synthesis.packaging import CustomerPackageBuilder
from adaptive_interface_synthesis.pipeline import SynthesisPipeline
from adaptive_interface_synthesis.util import read_json

FIXTURES = ROOT / "26_TESTS" / "fixtures"


class Pass04EvolutionaryRuleEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._temp = tempfile.TemporaryDirectory(prefix="ais-pass04-tests-")
        cls.root = Path(cls._temp.name)
        definitions = [
            (
                "train-simple",
                "simple_argparse_fixture.py",
                {"text": "architecture", "mode": "reverse", "repeat": 2, "prefix": "AIS:", "uppercase": True, "tag": 2},
                "TAG:TAG:AIS:ERUTCETIHCRA\nTAG:TAG:AIS:ERUTCETIHCRA",
                "training",
            ),
            (
                "train-grouped",
                "grouped_mutex_fixture.py",
                {"text": "architecture", "file": "", "format": "json", "repeat": 1, "uppercase": True, "prefix": "AIS:"},
                '{"value": "AIS:ARCHITECTURE"}',
                "training",
            ),
            (
                "train-fixed",
                "fixed_nargs_fixture.py",
                {"point": [1.5, 2.5], "labels": ["x", "y"]},
                "POINT:1.5,2.5 LABELS:x|y",
                "training",
            ),
            (
                "train-defaults",
                "defaults_and_required_fixture.py",
                {"items": ["a", "b"], "name": "demo", "limit": 3, "quiet": False, "cache": True},
                "demo:3:True:a,b",
                "training",
            ),
            (
                "holdout-choice-boolean",
                "holdout_choice_boolean_fixture.py",
                {"text": "architecture", "style": "title", "copies": 2, "loud": True},
                "ARCHITECTURE!\nARCHITECTURE!",
                "holdout",
            ),
            (
                "holdout-mutex-nargs",
                "holdout_mutex_nargs_fixture.py",
                {"text": "architecture", "number": None, "coords": [3, 7], "json": True},
                '{"coords": [3, 7], "source": "architecture"}',
                "holdout",
            ),
        ]
        cls.results = {}
        cls.corpus = []
        for fixture_id, filename, values, expected, split in definitions:
            result = SynthesisPipeline(cls.root / f"project-{fixture_id}").run(
                FIXTURES / filename,
                cls.root / f"output-{fixture_id}",
            )
            cls.results[fixture_id] = result
            cls.corpus.append(
                EvolutionFixture(
                    fixture_id=fixture_id,
                    package_root=result.package_directory,
                    values=values,
                    expected_stdout=expected,
                    split=split,
                )
            )
        cls.registry = cls.root / "registry" / "active_rules.json"
        cls.report = run_evolution_campaign(cls.corpus, registry_path=cls.registry)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._temp.cleanup()

    def test_rule_genome_is_formal_and_lineage_aware(self) -> None:
        seed = baseline_rule()
        self.assertIsInstance(seed, RuleGenome)
        payload = seed.to_dict()
        for field in [
            "rule_id",
            "parent_rule_id",
            "generation",
            "condition",
            "action",
            "affected_capabilities",
            "evidence_refs",
            "confidence",
            "support_boundary",
            "mutation_history",
            "status",
        ]:
            self.assertIn(field, payload)
        self.assertEqual(seed.generation, 0)
        self.assertIsNone(seed.parent_rule_id)

    def test_campaign_meets_population_generation_and_family_bounds(self) -> None:
        population = self.report["population"]
        self.assertEqual(self.report["status"], "PASS")
        self.assertGreaterEqual(population["generated_candidate_count"], 20)
        self.assertGreaterEqual(population["structurally_unique_candidate_count"], 20)
        self.assertGreaterEqual(population["mutation_family_count"], 5)
        self.assertEqual(population["generation_count_excluding_seed"], 3)
        self.assertLessEqual(
            self.report["budgets"]["observed_target_executions"],
            self.report["budgets"]["maximum_target_executions"],
        )

    def test_training_selection_does_not_use_holdout(self) -> None:
        corpus = self.report["corpus"]
        selection = self.report["training_selection"]
        self.assertFalse(selection["selection_used_holdout_data"])
        self.assertTrue(corpus["holdout_first_touched_after_training_selection"])
        self.assertEqual(len(corpus["training_fixture_ids"]), 4)
        self.assertEqual(len(corpus["holdout_fixture_ids"]), 2)
        self.assertTrue(set(corpus["training_fixture_ids"]).isdisjoint(corpus["holdout_fixture_ids"]))

    def test_winner_converges_through_three_refinement_generations(self) -> None:
        winner = self.report["accepted_rule"]
        self.assertEqual(winner["generation"], 3)
        self.assertEqual(winner["mutation_family"], "promotion_guard")
        self.assertEqual(winner["policy"]["scope_guard"], "literal_static_argparse_only")
        self.assertEqual(winner["policy"]["counterexample_guard"], "retained_counterexample_corpus_v1")
        self.assertEqual(winner["policy"]["promotion_guard"], "training_holdout_regression_transaction_v1")
        self.assertEqual(self.report["holdout_verification"]["status"], "PASS")
        self.assertTrue(self.report["holdout_verification"]["repeatable"])

    def test_lineage_references_existing_parents(self) -> None:
        lineage = self.report["lineage"]
        ids = {row["rule_id"] for row in lineage}
        seed = [row for row in lineage if row["generation"] == 0]
        self.assertEqual(len(seed), 1)
        for row in lineage:
            if row["parent_rule_id"] is not None:
                self.assertIn(row["parent_rule_id"], ids)
                parent = next(item for item in lineage if item["rule_id"] == row["parent_rule_id"])
                self.assertLess(parent["generation"], row["generation"])

    def test_counterexamples_are_minimal_internal_reproducers(self) -> None:
        corpus = self.report["retained_counterexamples"]
        self.assertGreater(len(corpus), 0)
        for counterexample in corpus:
            self.assertTrue(counterexample["counterexample_id"].startswith("CE-"))
            self.assertIn("minimal_token_delta", counterexample)
            self.assertIn("mutant_argv", counterexample)
            self.assertIn(counterexample["split"], {"training", "holdout"})
            self.assertIn("not customer-shippable", counterexample["truth"])

    def test_deduplication_retains_ranked_behavior_representatives(self) -> None:
        population = self.report["population"]
        dedupe = self.report["deduplication"]
        self.assertGreater(population["duplicate_rejection_count"], 0)
        self.assertLess(
            population["behaviorally_unique_retained_count"],
            population["structurally_unique_candidate_count"],
        )
        self.assertTrue(any(item["reason"] == "behavioral_duplicate_dominated" for item in dedupe["rejections"]))

    def test_failed_promotion_rolls_back_exact_snapshot_then_commits_winner(self) -> None:
        promotion = self.report["promotion_and_rollback"]
        failed = promotion["failed_promotion_probe"]
        accepted = promotion["accepted_promotion"]
        self.assertEqual(promotion["status"], "PASS")
        self.assertFalse(failed["gate_passed"])
        self.assertTrue(failed["rollback_performed"])
        self.assertTrue(failed["snapshot_restored_exactly"])
        self.assertTrue(accepted["gate_passed"])
        self.assertTrue(accepted["committed"])
        registry = read_json(self.registry)
        self.assertEqual(registry["status"], "ACCEPTED")
        self.assertEqual(registry["active_rule"]["rule_id"], self.report["accepted_rule"]["rule_id"])

    def test_campaign_replay_is_deterministic(self) -> None:
        replay = run_evolution_campaign(self.corpus, registry_path=self.root / "registry-replay" / "active_rules.json")
        self.assertEqual(replay["campaign_digest"], self.report["campaign_digest"])
        self.assertEqual(replay["accepted_rule"]["rule_id"], self.report["accepted_rule"]["rule_id"])
        self.assertEqual(replay["holdout_verification"]["first_run_behavior_fingerprint"], self.report["holdout_verification"]["first_run_behavior_fingerprint"])

    def test_customer_summary_excludes_population_and_raw_failures(self) -> None:
        summary = public_evolution_summary(self.report)
        text = json.dumps(summary, sort_keys=True)
        self.assertEqual(summary["status"], "PASS")
        self.assertTrue(summary["rollback_proof"])
        self.assertTrue(summary["promotion_committed"])
        for forbidden in ["candidate_evaluations", "retained_counterexamples", "observed_stderr", "mutant_argv", '"lineage":', '"fitness":']:
            self.assertNotIn(forbidden, text)

    def test_customer_package_receives_only_sanitized_evolution_receipt(self) -> None:
        representative = self.results["train-simple"]
        summary = public_evolution_summary(self.report)
        CustomerPackageBuilder.record_evolution_summary(representative.package_directory, summary)
        CustomerPackageBuilder(representative.package_zip.parent).finalize(representative.package_directory, representative.package_zip)
        with zipfile.ZipFile(representative.package_zip) as archive:
            combined = "\n".join(archive.read(name).decode("utf-8", errors="ignore") for name in archive.namelist())
        self.assertIn(self.report["accepted_rule"]["rule_id"], combined)
        for forbidden in ["candidate_evaluations", "retained_counterexamples", "observed_stderr", "mutant_argv", "behavioral_duplicate_dominated"]:
            self.assertNotIn(forbidden, combined)

    def test_cli_evolve_accepts_manifest_and_writes_report(self) -> None:
        manifest = self.root / "corpus.json"
        manifest.write_text(
            json.dumps(
                {
                    "fixtures": [
                        {
                            "fixture_id": fixture.fixture_id,
                            "package_root": str(fixture.package_root),
                            "values": fixture.values,
                            "expected_stdout": fixture.expected_stdout,
                            "split": fixture.split,
                        }
                        for fixture in self.corpus
                    ]
                }
            ),
            encoding="utf-8",
        )
        report_path = self.root / "cli-report.json"
        completed = subprocess.run(
            [
                sys.executable,
                "-m",
                "adaptive_interface_synthesis",
                "evolve",
                "--corpus",
                str(manifest),
                "--registry",
                str(self.root / "cli-registry.json"),
                "--report",
                str(report_path),
            ],
            cwd=ROOT,
            env={"PYTHONPATH": "src", "PYTHONDONTWRITEBYTECODE": "1"},
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], "PASS")
        self.assertEqual(read_json(report_path)["campaign_digest"], self.report["campaign_digest"])

    def test_campaign_fails_closed_without_two_holdouts(self) -> None:
        with self.assertRaises(VerificationError):
            run_evolution_campaign(
                [fixture for fixture in self.corpus if fixture.fixture_id != "holdout-mutex-nargs"],
                registry_path=self.root / "invalid-registry.json",
            )

    def test_campaign_fails_closed_on_execution_budget(self) -> None:
        with self.assertRaises(VerificationError):
            run_evolution_campaign(
                self.corpus,
                registry_path=self.root / "budget-registry.json",
                max_target_executions=20,
            )

    def test_pass04_version_and_boundary_are_in_generated_package(self) -> None:
        representative = self.results["train-simple"]
        self.assertEqual((representative.package_directory / "VERSION").read_text(encoding="utf-8").strip(), "0.5.0-dev5")
        model = read_json(representative.capability_model)
        self.assertEqual(model["model_version"], "0.5.0-dev5")
        self.assertEqual(model["safety"]["input_boundary"], "trusted_single_file_python_argparse_pass05")


if __name__ == "__main__":
    unittest.main()
