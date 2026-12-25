from __future__ import annotations

import json
import os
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
from adaptive_interface_synthesis.errors import UnsupportedProgram, VerificationError
from adaptive_interface_synthesis.gui_contract import build_gui_contract, validate_gui_contract
from adaptive_interface_synthesis.pipeline import SynthesisPipeline
from adaptive_interface_synthesis.rules import select_controls
from adaptive_interface_synthesis.util import read_json, sha256_file
from adaptive_interface_synthesis.validation import validate_capability_model


FIXTURES = ROOT / "26_TESTS" / "fixtures"
GROUPED = FIXTURES / "grouped_mutex_fixture.py"
DEFAULTS = FIXTURES / "defaults_and_required_fixture.py"
FIXED = FIXTURES / "fixed_nargs_fixture.py"


def adapter_build_only(package_root: Path, values: dict[str, object]) -> list[str]:
    values_path = package_root / "verification" / "test_values.json"
    values_path.write_text(json.dumps(values), encoding="utf-8")
    adapter = package_root / "application" / "generated_adapter" / "adapter.py"
    model = package_root / "application" / "capability_model" / "capability_model.json"
    program = next((package_root / "application" / "original_program").glob("*.py"))
    completed = subprocess.run(
        [sys.executable, str(adapter), "--model", str(model), "--program", str(program), "--values-json", str(values_path), "--build-only"],
        cwd=package_root,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise AssertionError(completed.stderr + completed.stdout)
    return json.loads(completed.stdout)["argv"]


class Pass02DeepenedSliceTests(unittest.TestCase):
    def test_discovers_argument_sections_and_nested_mutex(self) -> None:
        spec = extract_argparse_spec(GROUPED)
        self.assertEqual([group.title for group in spec.argument_groups], ["Input source", "Output options"])
        self.assertEqual(len(spec.mutually_exclusive_groups), 1)
        relation = spec.mutually_exclusive_groups[0]
        self.assertTrue(relation.required)
        self.assertEqual(relation.member_names, ["text", "file"])
        text = next(argument for argument in spec.arguments if argument.name == "text")
        self.assertEqual(text.section_id, spec.argument_groups[0].group_id)
        self.assertEqual(text.mutually_exclusive_group_id, relation.group_id)

    def test_gui_contract_covers_sections_and_relationships(self) -> None:
        selected, _ = select_controls(extract_argparse_spec(GROUPED))
        contract = build_gui_contract(selected)
        self.assertEqual(len(contract["sections"]), 3)
        self.assertEqual(contract["relationships"][0]["member_names"], ["text", "file"])
        self.assertIn("exactly one", contract["relationships"][0]["user_message"].lower())

    def test_grouped_pipeline_executes_and_records_repair_campaign(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(
                GROUPED,
                root / "output",
                allow_help_probe=True,
                verification_values={
                    "text": "hello",
                    "file": "",
                    "format": "plain",
                    "repeat": 2,
                    "uppercase": True,
                    "prefix": "X-",
                },
                expected_stdout="X-HELLO\nX-HELLO",
                run_mutation_campaign=True,
            )
            self.assertEqual(result.mutation_status, "REPAIRED_AND_REVERIFIED")
            acceptance = read_json(result.package_directory / "verification" / "package_acceptance.json")
            self.assertTrue(acceptance["mutation_campaign"]["disagreement_observed"])
            self.assertTrue(acceptance["mutation_campaign"]["repair_reverified"])
            internal = root / "project" / "28_EXPERIMENTS" / "mutation_reports" / f"{result.job_id}-pass02.json"
            self.assertTrue(internal.is_file())
            self.assertIn("mutant_argv", internal.read_text(encoding="utf-8"))

    def test_customer_zip_omits_raw_mutation_history(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(
                GROUPED,
                root / "output",
                verification_values={"text": "hello", "file": "", "format": "plain", "repeat": 1, "uppercase": False, "prefix": ""},
                expected_stdout="hello",
                run_mutation_campaign=True,
            )
            with zipfile.ZipFile(result.package_zip) as archive:
                combined = "\n".join(archive.read(name).decode("utf-8", errors="ignore") for name in archive.namelist())
            self.assertNotIn('"mutant_argv"', combined)
            self.assertNotIn('"observed_stderr"', combined)
            self.assertIn("REPAIRED_AND_REVERIFIED", combined)

    def test_required_mutex_rejects_zero_active_members(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(GROUPED, root / "output")
            values = {"text": "", "file": "", "format": "plain", "repeat": 1, "uppercase": False, "prefix": ""}
            values_path = result.package_directory / "verification" / "zero.json"
            values_path.write_text(json.dumps(values), encoding="utf-8")
            adapter = result.package_directory / "application" / "generated_adapter" / "adapter.py"
            model = result.capability_model
            program = next((result.package_directory / "application" / "original_program").glob("*.py"))
            completed = subprocess.run(
                [sys.executable, str(adapter), "--model", str(model), "--program", str(program), "--values-json", str(values_path), "--build-only"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("Choose exactly one", completed.stdout)

    def test_required_mutex_rejects_two_active_members(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_file = root / "input.txt"
            input_file.write_text("file", encoding="utf-8")
            result = SynthesisPipeline(root / "project").run(GROUPED, root / "output")
            values = {"text": "text", "file": str(input_file), "format": "plain", "repeat": 1, "uppercase": False, "prefix": ""}
            values_path = result.package_directory / "verification" / "two.json"
            values_path.write_text(json.dumps(values), encoding="utf-8")
            adapter = result.package_directory / "application" / "generated_adapter" / "adapter.py"
            program = next((result.package_directory / "application" / "original_program").glob("*.py"))
            completed = subprocess.run(
                [sys.executable, str(adapter), "--model", str(result.capability_model), "--program", str(program), "--values-json", str(values_path), "--build-only"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("mutually exclusive", completed.stdout)

    def test_optional_defaults_are_not_reemitted(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(DEFAULTS, root / "output")
            argv = adapter_build_only(
                result.package_directory,
                {"items": ["a", "b"], "name": "demo", "limit": 10, "quiet": False, "cache": True},
            )
            self.assertIn("--name", argv)
            self.assertNotIn("--limit", argv)
            self.assertNotIn("--quiet", argv)
            self.assertNotIn("--no-cache", argv)
            self.assertEqual(argv[-2:], ["--name", "demo"])

    def test_nondefault_values_and_fixed_nargs_serialize(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            defaults_result = SynthesisPipeline(root / "project1").run(DEFAULTS, root / "output1")
            argv = adapter_build_only(
                defaults_result.package_directory,
                {"items": ["a"], "name": "demo", "limit": 3, "quiet": True, "cache": False},
            )
            self.assertIn("--limit", argv)
            self.assertIn("--quiet", argv)
            self.assertIn("--no-cache", argv)
            fixed_result = SynthesisPipeline(root / "project2").run(
                FIXED,
                root / "output2",
                verification_values={"point": [1.5, 2.5], "labels": ["x", "y"]},
                expected_stdout="POINT:1.5,2.5 LABELS:x|y",
            )
            self.assertEqual(fixed_result.status, "PASS")

    def test_package_build_is_byte_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            kwargs = dict(
                allow_help_probe=True,
                verification_values={"text": "hello", "file": "", "format": "plain", "repeat": 1, "uppercase": False, "prefix": ""},
                expected_stdout="hello",
                run_mutation_campaign=True,
            )
            first = SynthesisPipeline(root / "project1").run(GROUPED, root / "out1", **kwargs)
            second = SynthesisPipeline(root / "project2").run(GROUPED, root / "out2", **kwargs)
            self.assertEqual(sha256_file(first.package_zip), sha256_file(second.package_zip))
            self.assertEqual(first.package_zip.read_bytes(), second.package_zip.read_bytes())

    def test_manifest_declares_reproducibility(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(GROUPED, root / "output")
            manifest = read_json(result.package_directory / "verification" / "release_manifest.json")
            self.assertTrue(manifest["reproducible_zip"])
            self.assertEqual(manifest["built_at_utc"], "1980-01-01T00:00:00Z")

    def test_gui_contract_mismatch_fails_validation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(GROUPED, root / "output")
            model = read_json(result.capability_model)
            contract = read_json(result.package_directory / "application" / "adaptive_gui_runtime" / "gui_contract.json")
            contract["control_order"] = list(reversed(contract["control_order"]))
            with self.assertRaises(VerificationError):
                validate_gui_contract(contract, model)

    def test_relationship_reference_corruption_fails_model_validation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(GROUPED, root / "output")
            model = read_json(result.capability_model)
            model["operations"][0]["relationships"][0]["member_names"].append("missing")
            model["gui"]["relationships"] = model["operations"][0]["relationships"]
            with self.assertRaises(VerificationError):
                validate_capability_model(model)

    def test_visual_gui_truth_remains_unverified(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = SynthesisPipeline(root / "project").run(GROUPED, root / "output")
            acceptance = read_json(result.package_directory / "verification" / "package_acceptance.json")
            self.assertEqual(acceptance["visual_gui_verification"], "NOT_PERFORMED")

    def test_unassigned_group_chain_fails_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            extract_argparse_spec(FIXTURES / "unsupported_unassigned_group_fixture.py")

    def test_nested_mutex_inside_mutex_fails_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            extract_argparse_spec(FIXTURES / "unsupported_nested_mutex_fixture.py")

    def test_custom_action_fails_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            extract_argparse_spec(FIXTURES / "unsupported_custom_action_fixture.py")

    def test_dynamic_group_title_fails_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            extract_argparse_spec(FIXTURES / "unsupported_dynamic_group_title_fixture.py")

    def test_mutation_campaign_requires_values(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                SynthesisPipeline(Path(temp) / "project").run(GROUPED, Path(temp) / "output", run_mutation_campaign=True)


if __name__ == "__main__":
    unittest.main()
