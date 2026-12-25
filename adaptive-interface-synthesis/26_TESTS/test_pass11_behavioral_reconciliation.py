from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.behavioral_discovery.claims import ReconciliationOutcome, validate_behavioral_claim
from adaptive_interface_synthesis.behavioral_discovery.promotion import evaluate_behavioral_promotion
from adaptive_interface_synthesis.contracts import (
    CURRENT_GUI_SCHEMA,
    CURRENT_PASS_ID,
    CURRENT_PROJECT_MODEL_SCHEMA,
    CURRENT_VERSION,
    current_schema_catalog,
)
from adaptive_interface_synthesis.errors import PackagingError
from adaptive_interface_synthesis.package_integrity import scan_structure
from adaptive_interface_synthesis.project_verification import _runtime_python_for_model
from adaptive_interface_synthesis.util import sha256_file

CAMPAIGN = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_11_BEHAVIORAL_PROMOTION_CAMPAIGN.json"
REPORTS = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass11_behavioral_promotion"
PACKAGES = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages/pass11_behavioral_promotions"
CLEAN = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_11_CLEAN_REBUILD.json"


class Pass11BehavioralReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.campaign = json.loads(CAMPAIGN.read_text(encoding="utf-8"))
        cls.semver_decision = json.loads((REPORTS / "semver_promotion.json").read_text(encoding="utf-8"))
        cls.cairo_decision = json.loads((REPORTS / "cairosvg_promotion.json").read_text(encoding="utf-8"))
        cls.semver_zip = PACKAGES / "pass_11_semver-3.0.4-adaptive-wrapper.zip"
        cls.cairo_zip = PACKAGES / "pass_11_cairosvg-2.8.2-adaptive-wrapper.zip"

    def _zip_json(self, archive_path: Path, suffix: str) -> dict:
        with zipfile.ZipFile(archive_path) as archive:
            name = next(item for item in archive.namelist() if item.endswith(suffix))
            return json.loads(archive.read(name))

    def test_01_current_version_is_aligned(self) -> None:
        self.assertEqual(CURRENT_PASS_ID, "PASS_12_GUI_VALIDATION")
        self.assertEqual(CURRENT_VERSION, "0.12.0-dev12")
        self.assertEqual((CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_GUI_SCHEMA), (9, 8))
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), CURRENT_VERSION)
        self.assertIn('version = "0.12.0.dev12"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    def test_02_schema_catalog_retains_pass10(self) -> None:
        catalog = current_schema_catalog()
        self.assertIn({"schema_version": 7, "model_version": "0.10.0-dev10", "gui_schema_version": 6}, catalog["historical_project_models"])
        self.assertEqual(catalog["current"]["project_capability_model"], 9)

    def test_03_campaign_passes_exact_scope(self) -> None:
        self.assertEqual(self.campaign["status"], "PASS")
        self.assertEqual(self.campaign["failure_count"], 0)
        self.assertEqual(self.campaign["summary"]["accepted_behavioral_targets"], 2)
        self.assertEqual(self.campaign["summary"]["provider_direct_promotions"], 0)

    def test_04_semver_and_cairo_promotions_are_accepted(self) -> None:
        for decision in (self.semver_decision, self.cairo_decision):
            self.assertEqual(decision["status"], "ACCEPTED")
            self.assertFalse(decision["provider_direct_promotion_authority"])
            self.assertEqual(decision["authority_id"], "behavioral_promotion_gate_v1")
            validate_behavioral_claim(decision["claim"], require_accepted=True)

    def test_05_legal_lifecycle_is_retained(self) -> None:
        expected = ["CANDIDATE", "EXPERIMENTAL", "HOLDOUT_VERIFIED", "PROVISIONALLY_PROMOTED", "ACCEPTED"]
        self.assertEqual(self.semver_decision["lifecycle"], expected)
        self.assertEqual(self.cairo_decision["lifecycle"], expected)

    def test_06_repeated_surfaces_are_deterministic(self) -> None:
        for decision in (self.semver_decision, self.cairo_decision):
            claim = decision["claim"]
            self.assertTrue(claim["deterministic_surface"])
            self.assertEqual(claim["repeated_discovery_count"], 2)
            self.assertGreaterEqual(claim["positive_execution_count"], 2)

    def test_07_negative_and_holdout_evidence_are_required(self) -> None:
        for decision in (self.semver_decision, self.cairo_decision):
            self.assertEqual(decision["negative_report"]["status"], "PASS")
            self.assertEqual(decision["holdout_report"]["status"], "PASS")
            self.assertGreaterEqual(decision["claim"]["negative_probe_count"], 1)
            self.assertGreaterEqual(decision["claim"]["holdout_execution_count"], 1)

    def test_08_provider_cannot_self_promote(self) -> None:
        decision = evaluate_behavioral_promotion(
            dict(self.semver_decision["claim"], lifecycle="CANDIDATE"),
            reconciliation=self.semver_decision["reconciliation"],
            negative_report=self.semver_decision["negative_report"],
            holdout_report=self.semver_decision["holdout_report"],
            provider_direct_promotion_authority=True,
        )
        self.assertEqual(decision["status"], "REJECTED")
        self.assertIn("must not own direct promotion authority", " ".join(decision["failures"]))

    def test_09_reconciliation_uses_canonical_outcome(self) -> None:
        self.assertEqual(self.semver_decision["reconciliation"]["status"], ReconciliationOutcome.BEHAVIORAL_SUPPLEMENT.value)
        self.assertEqual(self.cairo_decision["reconciliation"]["status"], ReconciliationOutcome.BEHAVIORAL_SUPPLEMENT.value)

    def test_10_semver_hierarchical_hypothesis_wins(self) -> None:
        grammar = self.campaign["grammar_competition"]
        self.assertEqual(grammar["winner"], "hierarchical-observed-leaves")
        flat = next(item for item in grammar["candidates"] if item["hypothesis_id"] == "flat-first-level-leaves")
        self.assertEqual(flat["status"], "REJECTED")
        self.assertIn("bump.major", flat["contradicted_observed_leaves"])

    def test_11_two_unseen_controls_remain_agreements(self) -> None:
        rows = self.campaign["holdout_controls"]
        self.assertEqual({item["label"] for item in rows}, {"idna_3_17", "url_normalize_3_0_0"})
        self.assertTrue(all(item["status"] == "AGREEMENT" for item in rows))

    def test_12_deliberate_rejection_rolls_back_exactly(self) -> None:
        rejection = self.campaign["deliberate_rejection"]
        self.assertEqual(rejection["decision"]["status"], "REJECTED")
        self.assertEqual(rejection["transaction"]["status"], "ROLLED_BACK")
        self.assertEqual(rejection["transaction"]["before_sha256"], rejection["transaction"]["after_sha256"])

    def test_13_semver_package_has_hierarchical_tree(self) -> None:
        model = self._zip_json(self.semver_zip, "capability_model.json")
        self.assertEqual(model["gui"]["navigation_mode"], "hierarchical_operation_tree")
        roots = {node["node_id"]: node for node in model["gui"]["operation_tree"]}
        self.assertIn("bump", roots)
        self.assertEqual({child["operation_id"] for child in roots["bump"]["children"]}, {"bump.major", "bump.minor", "bump.patch", "bump.prerelease", "bump.build"})

    def test_14_generated_gui_uses_treeview(self) -> None:
        with zipfile.ZipFile(self.semver_zip) as archive:
            gui_name = next(item for item in archive.namelist() if item.endswith("application/adaptive_gui_runtime/gui.py"))
            gui = archive.read(gui_name).decode("utf-8")
        self.assertIn("ttk.Treeview", gui)
        self.assertIn("_select_tree_operation", gui)

    def test_15_customer_receipts_disclose_support_source(self) -> None:
        for package in (self.semver_zip, self.cairo_zip):
            receipt = self._zip_json(package, "BEHAVIORAL_SUPPORT_RECEIPT.json")
            self.assertEqual(receipt["status"], "ACCEPTED")
            self.assertEqual(receipt["support_source"], "RESTRICTED_BEHAVIORAL_SUPPORT")
            self.assertFalse(receipt["provider_direct_promotion_authority"])
            self.assertFalse(receipt["raw_campaign_evidence_included"])

    def test_16_promoted_models_are_current_and_restricted(self) -> None:
        for package in (self.semver_zip, self.cairo_zip):
            model = self._zip_json(package, "capability_model.json")
            self.assertEqual((model["schema_version"], model["model_version"], model["gui"]["schema_version"]), (8, "0.11.0-dev11", 7))
            self.assertEqual(model["support_source"]["kind"], "RESTRICTED_BEHAVIORAL_SUPPORT")
            self.assertEqual(model["behavioral_support"]["status"], "ACCEPTED")

    def test_17_promoted_wrapper_verification_cases_passed(self) -> None:
        semver = self._zip_json(self.semver_zip, "pass11_behavioral_acceptance.json")
        cairo = self._zip_json(self.cairo_zip, "pass11_behavioral_acceptance.json")
        self.assertEqual(len(semver["package_verification"]["execution_cases"]), 3)
        self.assertEqual(len(cairo["package_verification"]["execution_cases"]), 1)
        self.assertTrue(all(item["launcher_returncode"] == 0 for item in semver["package_verification"]["execution_cases"] + cairo["package_verification"]["execution_cases"]))

    def test_18_static_lane_remains_static_verified(self) -> None:
        control = self.campaign["static_control"]
        self.assertEqual(control["support_source"]["kind"], "STATIC_VERIFIED")
        self.assertFalse(control["behavioral_challenger_enabled"])

    def test_19_clean_rebuild_is_byte_identical(self) -> None:
        report = json.loads(CLEAN.read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "PASS")
        self.assertTrue(report["byte_for_byte_identical"])
        self.assertEqual(report["first_sha256"], report["second_sha256"])

    def test_20_package_archives_are_valid(self) -> None:
        for package in (self.semver_zip, self.cairo_zip):
            self.assertTrue(package.is_file())
            with zipfile.ZipFile(package) as archive:
                self.assertIsNone(archive.testzip())

    def test_21_raw_internal_campaign_is_not_shipped(self) -> None:
        forbidden_tokens = ("PASS_11_BEHAVIORAL_PROMOTION_CAMPAIGN", "pass11_behavioral_promotion/", "mrcfile_rejected", "registry_transaction")
        for package in (self.semver_zip, self.cairo_zip):
            with zipfile.ZipFile(package) as archive:
                names = "\n".join(archive.namelist())
                text = "\n".join(archive.read(name).decode("utf-8", "ignore") for name in archive.namelist() if name.endswith((".json", ".md", ".py", ".txt")))
            self.assertFalse(any(token in names or token in text for token in forbidden_tokens))

    def test_22_windows_regex_examples_do_not_trigger_host_leak(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "example.py").write_text(r'pattern = r"[A-Za-z]:\\Directory\\file"\n', encoding="utf-8")
            scan_structure(root)

    def test_23_concrete_windows_user_path_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "receipt.txt").write_text(r'C:\Users\Person\secret.txt', encoding="utf-8")
            with self.assertRaises(PackagingError):
                scan_structure(root)

    def test_24_wheel_verification_uses_dependency_ready_interpreter(self) -> None:
        model = self._zip_json(self.cairo_zip, "capability_model.json")
        self.assertEqual(_runtime_python_for_model(model), sys.executable)

    def test_25_cli_exposes_separate_accepted_build_command(self) -> None:
        source = (ROOT / "src/adaptive_interface_synthesis/cli.py").read_text(encoding="utf-8")
        self.assertIn('"behavioral-build-accepted"', source)
        self.assertIn("BehavioralPromotionPipeline", source)

    def test_26_provider_contains_no_target_specific_branches(self) -> None:
        source = (ROOT / "src/adaptive_interface_synthesis/behavioral_discovery/provider.py").read_text(encoding="utf-8").lower()
        for name in ("semver", "cairosvg", "json5", "mrcfile", "chardet"):
            self.assertNotIn(name, source)

    def test_27_dual_source_identities_are_retained_honestly(self) -> None:
        for decision in (self.semver_decision, self.cairo_decision):
            claim = decision["claim"]
            self.assertRegex(claim["target_tree_sha256"], r"^[0-9a-f]{64}$")
            self.assertRegex(claim["external_source_receipt_tree_sha256"], r"^[0-9a-f]{64}$")
            self.assertNotEqual(claim["target_tree_sha256"], claim["external_source_receipt_tree_sha256"])

    def test_28_breadcrumbs_record_contemporaneous_pass11_work(self) -> None:
        root = (ROOT / "BREADCRUMB.md").read_text(encoding="utf-8")
        local = (ROOT / "src/adaptive_interface_synthesis/behavioral_discovery/BREADCRUMB.md").read_text(encoding="utf-8")
        self.assertIn("PASS 11 Start (Contemporaneous)", root)
        self.assertIn("PASS 11 Behavioral Promotion Work Begins (Contemporaneous)", local)
        self.assertIn("Candidate promotions", local)

    def test_29_release_remains_blocked(self) -> None:
        state = json.loads((ROOT / "00_PROJECT_CONTROL/project_state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["release_decision"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
