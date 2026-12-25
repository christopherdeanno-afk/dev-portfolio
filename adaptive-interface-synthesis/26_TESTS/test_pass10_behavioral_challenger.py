from __future__ import annotations

import json
import re
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.behavioral_discovery import BehavioralBudget
from adaptive_interface_synthesis.behavioral_discovery.help_parser import parse_help
from adaptive_interface_synthesis.contracts import CURRENT_GUI_SCHEMA, CURRENT_PASS_ID, CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_VERSION, current_schema_catalog
from adaptive_interface_synthesis.util import sha256_file

CAMPAIGN = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_10_BEHAVIORAL_CHALLENGER_CAMPAIGN.json"
REPORTS = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass10_behavioral_reports"
COUNTEREXAMPLES = ROOT / "08_RULE_MUTATION_ENGINE/real_ingestion_counterexamples"


class Pass10BehavioralChallengerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.campaign = json.loads(CAMPAIGN.read_text(encoding="utf-8"))
        cls.reports = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in REPORTS.glob("*.json")}
        cls.preview = ROOT / cls.campaign["preview"]["package_zip"]

    def test_01_current_version_is_aligned(self) -> None:
        self.assertEqual(CURRENT_PASS_ID, "PASS_12_GUI_VALIDATION")
        self.assertEqual(CURRENT_VERSION, "0.12.0-dev12")
        self.assertEqual((CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_GUI_SCHEMA), (9, 8))
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), CURRENT_VERSION)
        self.assertIn('version = "0.12.0.dev12"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    def test_02_provider_is_registered_disabled_by_default(self) -> None:
        registry = json.loads((ROOT / "37_PLUGIN_AND_EXPANSION_SYSTEM/plugin_registry/pass10_behavioral_challenger.json").read_text(encoding="utf-8"))
        disabled = json.loads((ROOT / "37_PLUGIN_AND_EXPANSION_SYSTEM/disabled_plugins/pass10_behavioral_challenger.json").read_text(encoding="utf-8"))
        self.assertFalse(registry["default_enabled"])
        self.assertFalse(registry["direct_promotion_authority"])
        self.assertTrue(disabled["disabled_by_default"])

    def test_03_budget_is_hard_bounded(self) -> None:
        BehavioralBudget(max_probes=50, max_depth=3).validate()
        with self.assertRaises(ValueError):
            BehavioralBudget(max_probes=201).validate()
        with self.assertRaises(ValueError):
            BehavioralBudget(max_depth=6).validate()

    def test_04_help_parser_recovers_choices(self) -> None:
        parsed = parse_help("""usage: tool [-f {pdf,png,svg}] input\n\npositional arguments:\n  input                 input filename\n\noptions:\n  -f, --format {pdf,png,svg}\n                        output format\n""", probe_id="unit")
        by_name = {item.name: item for item in parsed.arguments}
        self.assertEqual(by_name["format"].choices, ("pdf", "png", "svg"))
        self.assertTrue(by_name["input"].required)

    def test_05_help_parser_recovers_optional_repeated_positional(self) -> None:
        parsed = parse_help("""usage: tool [input ...]\n\npositional arguments:\n  input  input file\n""", probe_id="unit")
        self.assertEqual(parsed.arguments[0].name, "input")
        self.assertEqual(parsed.arguments[0].nargs, "*")
        self.assertFalse(parsed.arguments[0].required)

    def test_06_control_static_and_behavioral_surfaces_agree(self) -> None:
        reconciliation = self.reports["chardet_static_behavioral_reconciliation"]
        self.assertEqual(reconciliation["status"], "AGREEMENT")
        self.assertEqual(reconciliation["disagreements"], [])
        self.assertFalse(reconciliation["promotion_allowed"])

    def test_07_cairosvg_computed_choices_are_recovered_behaviorally(self) -> None:
        report = self.reports["cairosvg"]
        self.assertEqual(report["status"], "DISCOVERED")
        args = {item["name"]: item for item in report["operations"][0]["arguments"]}
        self.assertEqual(args["format"]["choices"], ["eps", "pdf", "png", "ps", "svg"])
        self.assertEqual(report["safe_executions"][0]["status"], "PASS")

    def test_08_json5_unreachable_parser_surface_is_recovered(self) -> None:
        report = self.reports["json5"]
        self.assertEqual(report["status"], "DISCOVERED")
        names = {item["name"] for item in report["operations"][0]["arguments"]}
        self.assertIn("file", names)
        self.assertIn("quote_style", names)
        self.assertEqual(report["safe_executions"][0]["status"], "PASS")

    def test_09_multi_entry_point_distribution_becomes_catalog(self) -> None:
        report = self.reports["mrcfile_catalog"]
        self.assertEqual(report["status"], "CATALOG_ONLY")
        self.assertEqual({item["name"] for item in report["entry_point_catalog"]}, {"mrcfile-header", "mrcfile-validate"})
        self.assertEqual(report["probe_count"], 0)

    def test_10_selected_mrcfile_entry_points_are_discovered(self) -> None:
        for label in ("mrcfile_header", "mrcfile_validate"):
            report = self.reports[label]
            self.assertEqual(report["status"], "DISCOVERED")
            self.assertEqual(len(report["operations"]), 1)
            self.assertEqual(report["safe_executions"][0]["status"], "PASS")

    def test_11_nested_semver_hierarchy_has_eight_leaf_operations(self) -> None:
        report = self.reports["semver"]
        ids = {item["operation_id"] for item in report["operations"]}
        self.assertEqual(len(ids), 8)
        self.assertIn("bump.major", ids)
        self.assertIn("nextver", ids)

    def test_12_all_semver_safe_examples_passed(self) -> None:
        executions = self.reports["semver"]["safe_executions"]
        self.assertEqual(len(executions), 8)
        self.assertTrue(all(item["status"] == "PASS" for item in executions))

    def test_13_campaign_counts_are_exact(self) -> None:
        summary = self.campaign["summary"]
        self.assertEqual(self.campaign["status"], "PASS")
        self.assertEqual(summary["case_count"], 7)
        self.assertEqual(summary["operation_count"], 13)
        self.assertEqual(summary["probe_count"], 45)
        self.assertEqual(summary["safe_execution_passes"], 13)
        self.assertEqual(summary["safe_execution_failures"], 0)

    def test_14_campaign_promoted_nothing(self) -> None:
        summary = self.campaign["summary"]
        self.assertEqual(summary["promoted_rules"], 0)
        self.assertEqual(summary["customer_support_claims"], 0)
        for row in self.campaign["cases"]:
            self.assertFalse(row["promotion_allowed"])

    def test_15_all_four_counterexamples_received_challenge_evidence(self) -> None:
        records = [json.loads(path.read_text(encoding="utf-8")) for path in COUNTEREXAMPLES.glob("real-ingestion-*.json")]
        self.assertEqual(len(records), 4)
        for record in records:
            challenge = record["pass10_behavioral_challenge"]
            self.assertFalse(challenge["promotion_allowed"])
            self.assertIn("NOT_PROMOTED", challenge["status"])
            self.assertEqual(record["status"], "UNRESOLVED")

    def test_16_preview_package_exists_and_hash_matches(self) -> None:
        self.assertTrue(self.preview.is_file())
        self.assertEqual(sha256_file(self.preview), self.campaign["preview"]["package_sha256"])
        with zipfile.ZipFile(self.preview) as archive:
            self.assertIsNone(archive.testzip())

    def test_17_preview_model_uses_current_contract_and_is_not_promoted(self) -> None:
        with zipfile.ZipFile(self.preview) as archive:
            model_name = next(name for name in archive.namelist() if name.endswith("application/capability_model/capability_model.json"))
            marker_name = next(name for name in archive.namelist() if name.endswith("verification/EXPERIMENTAL_BEHAVIORAL_PREVIEW.json"))
            model = json.loads(archive.read(model_name))
            marker = json.loads(archive.read(marker_name))
        self.assertEqual((model["schema_version"], model["model_version"], model["gui"]["schema_version"]), (7, "0.10.0-dev10", 6))
        self.assertEqual(model["truth_status"], "experimental_behavioral_surface_not_promoted")
        self.assertFalse(marker["promotion_allowed"])
        self.assertFalse(marker["customer_support_claim"])

    def test_18_preview_verification_executed_three_operations(self) -> None:
        with zipfile.ZipFile(self.preview) as archive:
            name = next(name for name in archive.namelist() if name.endswith("verification/behavioral_preview_acceptance.json"))
            acceptance = json.loads(archive.read(name))
        cases = acceptance["package_verification"]["execution_cases"]
        self.assertEqual(len(cases), 3)
        self.assertTrue(all(item["launcher_returncode"] == 0 for item in cases))
        self.assertEqual(acceptance["promotion_status"], "NOT_PROMOTED")

    def test_19_cli_exposes_explicit_experimental_activation(self) -> None:
        source = (ROOT / "src/adaptive_interface_synthesis/cli.py").read_text(encoding="utf-8")
        self.assertIn('"behavioral-discover"', source)
        self.assertIn('"behavioral-preview"', source)
        self.assertIn('"--experimental-behavioral-challenger"', source)

    def test_20_static_pipeline_default_does_not_enable_challenger(self) -> None:
        source = (ROOT / "src/adaptive_interface_synthesis/external_pipeline.py").read_text(encoding="utf-8")
        self.assertIn("allow_behavioral_challenger: bool = False", source)
        self.assertIn("if allow_behavioral_challenger:", source)

    def test_21_only_shared_supervisor_owns_subprocesses(self) -> None:
        violations = []
        for path in sorted((ROOT / "src/adaptive_interface_synthesis").rglob("*.py")):
            if path.name == "execution_supervisor.py":
                continue
            text = path.read_text(encoding="utf-8")
            if re.search(r"\bimport\s+subprocess\b|subprocess\.(?:run|Popen)", text):
                violations.append(str(path.relative_to(ROOT)))
        self.assertEqual(violations, [])

    def test_22_provider_contains_no_target_specific_package_branches(self) -> None:
        source = (ROOT / "src/adaptive_interface_synthesis/behavioral_discovery/provider.py").read_text(encoding="utf-8").lower()
        for package in ("cairosvg", "json5", "mrcfile", "semver", "chardet"):
            self.assertNotIn(package, source)

    def test_23_current_schema_catalog_retains_pass09_history(self) -> None:
        catalog = current_schema_catalog()
        self.assertEqual(catalog["current"]["project_capability_model"], 9)
        self.assertIn({"schema_version": 6, "model_version": "0.9.0-dev9", "gui_schema_version": 5}, catalog["historical_project_models"])

    def test_24_preview_contains_no_russian_doll_material(self) -> None:
        forbidden = {"PROJECT_TRUTH.md", "START_HERE.md", "HANDOFF.md", "russian_doll_config.json"}
        with zipfile.ZipFile(self.preview) as archive:
            hits = [name for name in archive.namelist() if Path(name).name in forbidden]
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
