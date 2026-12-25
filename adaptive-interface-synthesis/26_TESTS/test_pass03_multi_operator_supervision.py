from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.errors import VerificationError
from adaptive_interface_synthesis.mutation import _FACTORIES, _load_generated_adapter, public_mutation_summary
from adaptive_interface_synthesis.pipeline import SynthesisPipeline
from adaptive_interface_synthesis.util import read_json
from adaptive_interface_synthesis.validation import validate_capability_model

FIXTURES = ROOT / "26_TESTS" / "fixtures"
SIMPLE = FIXTURES / "simple_argparse_fixture.py"
GROUPED = FIXTURES / "grouped_mutex_fixture.py"
FIXED = FIXTURES / "fixed_nargs_fixture.py"
DEFAULTS = FIXTURES / "defaults_and_required_fixture.py"
TIMEOUT = FIXTURES / "timeout_process_tree_fixture.py"
POSITIONAL_ONLY = FIXTURES / "positional_only_fixture.py"


class Pass03MultiOperatorAndSupervisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._temp = tempfile.TemporaryDirectory(prefix="ais-pass03-tests-")
        cls.root = Path(cls._temp.name)
        cls.simple = SynthesisPipeline(cls.root / "simple_project").run(
            SIMPLE,
            cls.root / "simple_output",
            verification_values={
                "text": "architecture",
                "mode": "reverse",
                "repeat": 2,
                "prefix": "AIS:",
                "uppercase": True,
                "tag": 2,
            },
            expected_stdout="TAG:TAG:AIS:ERUTCETIHCRA\nTAG:TAG:AIS:ERUTCETIHCRA",
            run_mutation_campaign=True,
        )
        cls.grouped = SynthesisPipeline(cls.root / "grouped_project").run(GROUPED, cls.root / "grouped_output")
        cls.fixed = SynthesisPipeline(cls.root / "fixed_project").run(FIXED, cls.root / "fixed_output")
        cls.defaults = SynthesisPipeline(cls.root / "defaults_project").run(DEFAULTS, cls.root / "defaults_output")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._temp.cleanup()

    @staticmethod
    def _internal_report(result: object, project_root: Path) -> dict[str, object]:
        job_id = getattr(result, "job_id")
        return read_json(project_root / "28_EXPERIMENTS" / "mutation_reports" / f"{job_id}-pass03.json")

    @staticmethod
    def _applicable_operators(result: object, values: dict[str, object]) -> list[str]:
        package = getattr(result, "package_directory")
        model_path = getattr(result, "capability_model")
        model = read_json(model_path)
        adapter_path = package / "application" / "generated_adapter" / "adapter.py"
        program = next((package / "application" / "original_program").glob("*.py"))
        adapter = _load_generated_adapter(adapter_path)
        canonical = adapter.build_argv(model, values, program)
        return [case.operator for factory in _FACTORIES if (case := factory(model, values, canonical)) is not None]

    def test_simple_campaign_runs_four_distinct_mutation_families(self) -> None:
        report = self._internal_report(self.simple, self.root / "simple_project")
        self.assertEqual(report["status"], "REPAIRED_AND_REVERIFIED")
        self.assertEqual(
            set(report["operators"]),
            {
                "drop_optional_flag_keep_value",
                "replace_choice_with_invalid_literal",
                "drop_active_boolean_flag",
                "decrement_count_occurrence",
            },
        )
        self.assertEqual(report["operator_count"], 4)

    def test_grouped_model_generates_mutex_relationship_mutation(self) -> None:
        operators = self._applicable_operators(
            self.grouped,
            {"text": "architecture", "file": "", "format": "json", "repeat": 1, "uppercase": True, "prefix": "AIS:"},
        )
        self.assertIn("activate_mutually_exclusive_peer", operators)

    def test_fixed_nargs_model_generates_cardinality_mutation(self) -> None:
        operators = self._applicable_operators(self.fixed, {"point": [1.5, 2.5], "labels": ["x", "y"]})
        self.assertIn("truncate_fixed_nargs", operators)

    def test_required_optional_model_generates_omission_mutation(self) -> None:
        operators = self._applicable_operators(
            self.defaults,
            {"items": ["a", "b"], "name": "demo", "limit": 3, "quiet": False, "cache": True},
        )
        self.assertIn("omit_required_optional", operators)

    def test_each_repair_is_selected_from_ranked_evidence(self) -> None:
        report = self._internal_report(self.simple, self.root / "simple_project")
        for case in report["cases"]:
            selection = case["repair_selection"]
            scores = [candidate["score"] for candidate in selection["candidates"]]
            self.assertEqual(scores, sorted(scores, reverse=True))
            self.assertEqual(selection["selected_strategy"], "rebuild_from_verified_capability_model")
            selected = [candidate for candidate in selection["candidates"] if candidate["selected"]]
            self.assertEqual(len(selected), 1)
            self.assertEqual(selected[0]["evidence_tier"], "verified")

    def test_execution_count_requires_fresh_mutant_and_repair_execution_per_case(self) -> None:
        report = self._internal_report(self.simple, self.root / "simple_project")
        self.assertEqual(report["execution_count"], report["operator_count"] * 2)
        self.assertTrue(report["all_repairs_reverified"])

    def test_public_mutation_summary_contains_no_raw_campaign_material(self) -> None:
        report = self._internal_report(self.simple, self.root / "simple_project")
        summary = public_mutation_summary(report)
        text = json.dumps(summary, sort_keys=True)
        self.assertEqual(summary["operator_count"], len(report["cases"]))
        self.assertNotIn("mutant_argv", text)
        self.assertNotIn("observed_stderr", text)
        self.assertNotIn("repair_candidates", text)

    def test_customer_zip_excludes_multi_operator_raw_evidence(self) -> None:
        with zipfile.ZipFile(self.simple.package_zip) as archive:
            combined = "\n".join(archive.read(name).decode("utf-8", errors="ignore") for name in archive.namelist())
        for forbidden in ["mutant_argv", "observed_stderr", "repair_selection", "__AIS_INVALID_CHOICE__"]:
            self.assertNotIn(forbidden, combined)
        self.assertIn("replace_choice_with_invalid_literal", combined)

    def test_timeout_supervisor_terminates_descendant_process_group(self) -> None:
        if os.name != "posix":
            self.skipTest("PASS 03 process-group evidence is POSIX-specific")
        result = SynthesisPipeline(self.root / "timeout_project").run(TIMEOUT, self.root / "timeout_output")
        sentinel = self.root / "orphan_sentinel.txt"
        values_path = result.package_directory / "verification" / "timeout_values.json"
        values_path.write_text(json.dumps({"sentinel": str(sentinel), "child_delay": 1.2}), encoding="utf-8")
        adapter = result.package_directory / "application" / "generated_adapter" / "adapter.py"
        program = next((result.package_directory / "application" / "original_program").glob("*.py"))
        completed = subprocess.run(
            [
                sys.executable,
                str(adapter),
                "--model",
                str(result.capability_model),
                "--program",
                str(program),
                "--values-json",
                str(values_path),
                "--timeout",
                "0.25",
            ],
            cwd=result.package_directory,
            text=True,
            capture_output=True,
            timeout=8,
            check=False,
        )
        self.assertEqual(completed.returncode, 124)
        payload = json.loads(completed.stdout)
        self.assertTrue(payload["timed_out"])
        self.assertEqual(payload["termination"]["scope"], "posix_process_group")
        self.assertTrue(payload["termination"]["terminate_sent"])
        time.sleep(1.5)
        self.assertFalse(sentinel.exists(), "descendant escaped timeout supervision and wrote the sentinel")

    def test_normal_execution_reports_supervision_without_signalling(self) -> None:
        acceptance = read_json(self.simple.package_directory / "verification" / "package_acceptance.json")
        result = acceptance["adapter_execution"]["result"]
        self.assertFalse(result["timed_out"])
        self.assertFalse(result["termination"]["terminate_sent"])
        self.assertFalse(result["termination"]["kill_sent"])

    def test_generated_gui_uses_shared_process_group_supervisor(self) -> None:
        gui = (self.simple.package_directory / "application" / "adaptive_gui_runtime" / "gui.py").read_text(encoding="utf-8")
        runtime = (self.simple.package_directory / "application" / "runtime" / "execution_supervisor.py").read_text(encoding="utf-8")
        self.assertIn("ExecutionSession", gui)
        self.assertNotIn("subprocess.Popen", gui)
        self.assertIn('start_new_session=os.name == "posix"', runtime)
        self.assertIn("os.killpg(process.pid, sig)", runtime)
        self.assertIn("signal.SIGKILL", runtime)

    def test_capability_validator_rejects_removed_supervision_contract(self) -> None:
        model = read_json(self.simple.capability_model)
        del model["operations"][0]["execution"]["timeout_supervision"]
        with self.assertRaises(VerificationError):
            validate_capability_model(model)

    def test_mutation_campaign_fails_closed_when_no_operator_applies(self) -> None:
        with self.assertRaises(VerificationError):
            SynthesisPipeline(self.root / "none_project").run(
                POSITIONAL_ONLY,
                self.root / "none_output",
                verification_values={"value": "hello"},
                expected_stdout="hello",
                run_mutation_campaign=True,
            )

    def test_current_pass_version_is_retained_in_customer_package(self) -> None:
        self.assertEqual((self.simple.package_directory / "VERSION").read_text(encoding="utf-8").strip(), "0.5.0-dev5")
        model = read_json(self.simple.capability_model)
        self.assertEqual(model["model_version"], "0.5.0-dev5")
        self.assertEqual(model["safety"]["input_boundary"], "trusted_single_file_python_argparse_pass05")


if __name__ == "__main__":
    unittest.main()
