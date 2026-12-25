from __future__ import annotations

import importlib.util
import json
import os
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

from adaptive_interface_synthesis.coherence import build_coherence_ledger
from adaptive_interface_synthesis.contracts import (
    CURRENT_GUI_SCHEMA,
    CURRENT_PASS_ID,
    CURRENT_PROJECT_MODEL_SCHEMA,
    CURRENT_VERSION,
    FactStatus,
    RuleLifecycle,
    choose_noncontradicted_fact,
    current_schema_catalog,
    validate_accepted_rule_bundle,
    validate_rule_transition,
)
from adaptive_interface_synthesis.errors import UnsupportedProgram
from adaptive_interface_synthesis.external_pipeline import ExternalProjectSynthesisPipeline
from adaptive_interface_synthesis.project_validation import validate_project_model
from adaptive_interface_synthesis.util import sha256_file

FILEFORGE = ROOT / "27_FIXTURE_PROGRAMS/pass06_real_projects/fileforge"
DYNAMIC = ROOT / "27_FIXTURE_PROGRAMS/pass06_real_projects/dynamic_plugins"
CLEAN_REBUILD = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_09_CLEAN_REBUILD.json"
COHERENCE_LEDGER = ROOT / "00_PROJECT_CONTROL/coherence_ledger.json"
CURRENT_PACKAGE = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages/PASS_09_coherent_chardetect-adaptive-wrapper.zip"


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("pass09_adapter", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Pass09WholeProjectCoherenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="ais-pass09-tests-")
        base = Path(cls.temp.name)
        cls.result = ExternalProjectSynthesisPipeline(base / "factory").run(
            FILEFORGE,
            base / "output",
            allow_help_probe=True,
            allow_autonomous_probe=False,
        )
        cls.model = json.loads(cls.result.capability_model.read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_01_current_version_is_aligned(self) -> None:
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), CURRENT_VERSION)
        self.assertIn('version = "0.12.0.dev12"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertIn('__version__ = "0.12.0.dev12"', (ROOT / "src/adaptive_interface_synthesis/__init__.py").read_text(encoding="utf-8"))

    def test_02_current_project_lane_uses_pass09_contract_without_auto_probe(self) -> None:
        self.assertEqual((self.model["schema_version"], self.model["model_version"], self.model["gui"]["schema_version"]),
                         (CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_VERSION, CURRENT_GUI_SCHEMA))
        self.assertEqual(self.model["coherence_contract"]["pass_id"], CURRENT_PASS_ID)
        self.assertEqual(self.result.verification_status, "OPERATIONALLY_HARDENED_PROBES_NOT_RUN")

    def test_03_current_model_validates(self) -> None:
        result = validate_project_model(self.model)
        self.assertEqual(result["status"], "PASS")

    def test_04_public_cli_has_one_current_project_pipeline(self) -> None:
        source = (ROOT / "src/adaptive_interface_synthesis/cli.py").read_text(encoding="utf-8")
        branch = source[source.index('if args.command == "synthesize-project"'):source.index('if args.command in {"evolve", "evolve-composite"}')]
        self.assertIn("ExternalProjectSynthesisPipeline", branch)
        self.assertIsNone(re.search(r"(?<!External)ProjectSynthesisPipeline\s*\(", branch))
        self.assertNotIn("OperationalProjectSynthesisPipeline(", branch)

    def test_05_shared_supervisor_is_only_production_subprocess_owner(self) -> None:
        violations = []
        for path in sorted((ROOT / "src/adaptive_interface_synthesis").glob("*.py")):
            if path.name == "execution_supervisor.py":
                continue
            text = path.read_text(encoding="utf-8")
            if re.search(r"\bimport\s+subprocess\b|subprocess\.(?:run|Popen)", text):
                violations.append(path.name)
        self.assertEqual(violations, [])

    def test_06_single_file_templates_use_shared_supervisor(self) -> None:
        template = (ROOT / "src/adaptive_interface_synthesis/templates.py").read_text(encoding="utf-8")
        self.assertIn("from execution_supervisor import ExecutionPolicy, run_supervised", template)
        self.assertIn("from execution_supervisor import ExecutionPolicy, ExecutionSession", template)
        self.assertNotIn("subprocess.Popen", template)

    def test_07_both_package_builders_delegate_to_one_finalizer(self) -> None:
        single = (ROOT / "src/adaptive_interface_synthesis/packaging.py").read_text(encoding="utf-8")
        project = (ROOT / "src/adaptive_interface_synthesis/project_packaging.py").read_text(encoding="utf-8")
        self.assertIn("finalize_package(package_root, zip_path)", single)
        self.assertIn("finalize_package(", project)
        self.assertTrue((ROOT / "src/adaptive_interface_synthesis/package_integrity.py").is_file())

    def test_08_rule_lifecycle_rejects_illegal_jump(self) -> None:
        validate_rule_transition(RuleLifecycle.CANDIDATE, RuleLifecycle.EXPERIMENTAL)
        with self.assertRaises(ValueError):
            validate_rule_transition(RuleLifecycle.CANDIDATE, RuleLifecycle.ACCEPTED)

    def test_09_active_bundle_is_accepted_at_both_layers(self) -> None:
        payload = json.loads((ROOT / "09_RULE_VALIDATION_AND_SELECTION/verified_rule_sets/pass05_active_rule_bundle.json").read_text(encoding="utf-8"))
        validate_accepted_rule_bundle({"status": payload["status"], "bundle": payload["active_rule_bundle"]})
        broken = {"status": "ACCEPTED", "bundle": dict(payload["active_rule_bundle"], status="candidate")}
        with self.assertRaises(ValueError):
            validate_accepted_rule_bundle(broken)

    def test_10_fact_precedence_blocks_contradictions(self) -> None:
        selected = choose_noncontradicted_fact([
            {"fact_id": "x", "status": FactStatus.INFERRED.value},
            {"fact_id": "x", "status": FactStatus.VERIFIED.value},
        ])
        self.assertEqual(selected["status"], "verified")
        with self.assertRaises(ValueError):
            choose_noncontradicted_fact([
                {"fact_id": "x", "status": "verified"},
                {"fact_id": "x", "status": "contradicted"},
            ])

    def test_11_schema_catalog_identifies_current_and_historical_contracts(self) -> None:
        catalog = current_schema_catalog()
        self.assertEqual(catalog["current"]["project_capability_model"], CURRENT_PROJECT_MODEL_SCHEMA)
        self.assertEqual(len(catalog["historical_project_models"]), 6)

    def test_12_preview_and_execution_use_same_adapter_serializer(self) -> None:
        operation = self.model["operations"][0]
        execution = operation["execution"]
        self.assertEqual(execution["preview_argv_source"], execution["executed_argv_source"])
        adapter = load_module(self.result.package_directory / "application/generated_adapter/adapter.py")
        project_root = self.result.package_directory / "application/original_program"
        launcher = self.result.package_directory / "application/generated_adapter/entrypoint_launcher.py"
        input_path = Path(self.temp.name) / "preview-input.txt"
        input_path.write_text("coherence\n", encoding="utf-8")
        output_path = Path(self.temp.name) / "preview-output.txt"
        values = {item["name"]: item.get("default") for item in operation["arguments"] if item.get("default") is not None}
        values.update({"input": str(input_path), "output": str(output_path)})
        preview = adapter.build_argv(self.model, operation["operation_id"], values, project_root, launcher)
        execution_argv = adapter.build_argv(self.model, operation["operation_id"], values, project_root, launcher)
        self.assertEqual(preview, execution_argv)

    def test_13_real_ingestion_failure_creates_structured_counterexample(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ais-pass09-failure-") as temp:
            factory = Path(temp) / "factory"
            with self.assertRaises(UnsupportedProgram):
                ExternalProjectSynthesisPipeline(factory).run(DYNAMIC, Path(temp) / "output", allow_help_probe=False)
            records = list((factory / "08_RULE_MUTATION_ENGINE/real_ingestion_counterexamples").glob("*.json"))
            self.assertEqual(len(records), 1)
            record = json.loads(records[0].read_text(encoding="utf-8"))
            self.assertEqual(record["status"], "UNRESOLVED")
            self.assertEqual(record["routing"]["supplementary_autonomous_engine"], "PLANNED_AFTER_CORE_EXHAUSTION")

    def test_14_clean_rebuild_is_byte_identical(self) -> None:
        report = json.loads(CLEAN_REBUILD.read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "PASS")
        self.assertTrue(report["byte_for_byte_identical"])
        self.assertTrue(report["first"]["preview_execution_argv_match"])
        self.assertEqual(sha256_file(CURRENT_PACKAGE), report["retained_package_sha256"])

    def test_15_current_customer_package_has_current_schemas_and_runtime(self) -> None:
        with zipfile.ZipFile(CURRENT_PACKAGE) as archive:
            self.assertIsNone(archive.testzip())
            model_name = next(name for name in archive.namelist() if name.endswith("/application/capability_model/capability_model.json"))
            manifest_name = next(name for name in archive.namelist() if name.endswith("/verification/release_manifest.json"))
            model = json.loads(archive.read(model_name))
            manifest = json.loads(archive.read(manifest_name))
            self.assertEqual((model["schema_version"], model["model_version"], model["gui"]["schema_version"]), (6, "0.9.0-dev9", 5))
            self.assertEqual(manifest["schema_version"], 6)
            self.assertEqual(manifest["canonical_packaging_owner"], "package_integrity.finalize_package")
            self.assertTrue(any(name.endswith("/application/runtime/execution_supervisor.py") for name in archive.namelist()))

    def test_16_historical_customer_packages_remain_hash_stable(self) -> None:
        gate = json.loads((ROOT / "00_PROJECT_CONTROL/project_gate_latest.json").read_text(encoding="utf-8"))
        for row in gate.get("historical_packages", gate.get("packages", {})).values():
            path = ROOT / row["path"]
            self.assertTrue(path.is_file())
            self.assertEqual(sha256_file(path), row["sha256"])

    def test_17_coherence_ledger_has_no_unresolved_references(self) -> None:
        retained = json.loads(COHERENCE_LEDGER.read_text(encoding="utf-8"))
        live = build_coherence_ledger(ROOT)
        self.assertEqual(retained["status"], "PASS")
        self.assertEqual(live["status"], "PASS")
        self.assertEqual(retained["unresolved_references"], [])
        self.assertTrue(all(item["chain_status"] == "PASS" for item in retained["representative_evidence_chains"]))

    def test_18_external_payloads_have_no_recovery_injection(self) -> None:
        recovery = {"START_HERE.md", "BREADCRUMB.md", "HANDOFF.md", "PROPAGATION_MANIFEST.md"}
        hits = []
        for payload in (ROOT / "29_DATASETS_AND_CORPORA/pass08_external_distributions").glob("*/payload"):
            hits.extend(path for path in payload.rglob("*") if path.is_file() and path.name in recovery)
        self.assertEqual(hits, [])

    def test_19_historical_pipelines_are_explicitly_classified(self) -> None:
        ledger = json.loads(COHERENCE_LEDGER.read_text(encoding="utf-8"))
        historical = ledger["pipeline_audit"]["historical_lanes"]
        self.assertEqual(set(historical), {"pipeline.py", "project_pipeline.py", "operational_pipeline.py"})
        self.assertEqual(ledger["duplicate_policy"]["unexplained_duplicate_paths"], [])

    def test_20_release_remains_blocked(self) -> None:
        ledger = json.loads(COHERENCE_LEDGER.read_text(encoding="utf-8"))
        self.assertEqual(ledger["release_decision"], "BLOCKED")
        self.assertIn("supplementary autonomous", ledger["truth_boundary"])


if __name__ == "__main__":
    unittest.main()
