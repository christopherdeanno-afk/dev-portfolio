from __future__ import annotations

import json
import os
import stat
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
from adaptive_interface_synthesis.errors import IntakeRejected, UnsupportedProgram
from adaptive_interface_synthesis.intake import IntakeManager
from adaptive_interface_synthesis.pipeline import SynthesisPipeline
from adaptive_interface_synthesis.util import read_json, sha256_file
from adaptive_interface_synthesis.validation import validate_capability_model
from adaptive_interface_synthesis.errors import VerificationError


FIXTURES = ROOT / "26_TESTS" / "fixtures"
SUPPORTED = FIXTURES / "simple_argparse_fixture.py"


class Pass01VerticalSliceTests(unittest.TestCase):
    def test_static_extractor_discovers_supported_controls(self) -> None:
        spec = extract_argparse_spec(SUPPORTED)
        by_name = {argument.name: argument for argument in spec.arguments}
        self.assertEqual(len(by_name), 6)
        self.assertEqual(by_name["text"].control, "text_entry")
        self.assertTrue(by_name["text"].required)
        self.assertEqual(by_name["mode"].control, "choice_select")
        self.assertEqual(by_name["repeat"].value_type, "integer")
        self.assertEqual(by_name["uppercase"].control, "checkbox")
        self.assertEqual(by_name["tag"].action, "count")

    def test_subcommands_fail_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram) as context:
            extract_argparse_spec(FIXTURES / "unsupported_subcommands_fixture.py")
        self.assertIn("outside the first bounded", str(context.exception))

    def test_dynamic_argument_names_fail_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            extract_argparse_spec(FIXTURES / "dynamic_argument_fixture.py")

    def test_extractor_does_not_import_or_execute_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "danger.py"
            marker = Path(temp) / "executed.txt"
            source.write_text(
                "import argparse\n"
                f"open({str(marker)!r}, 'w').write('executed')\n"
                "parser = argparse.ArgumentParser()\n"
                "parser.add_argument('--value')\n"
                "args = parser.parse_args()\n",
                encoding="utf-8",
            )
            spec = extract_argparse_spec(source)
            self.assertEqual(spec.arguments[0].name, "value")
            self.assertFalse(marker.exists())

    def test_intake_rejects_symlink_and_preserves_read_only_original(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            project = temp_path / "project"
            link = temp_path / "link.py"
            link.symlink_to(SUPPORTED)
            with self.assertRaises(IntakeRejected):
                IntakeManager(project).accept(link)
            receipt = IntakeManager(project).accept(SUPPORTED)
            immutable = Path(receipt.immutable_copy)
            self.assertEqual(sha256_file(immutable), sha256_file(SUPPORTED))
            self.assertEqual(immutable.stat().st_mode & 0o222, 0)

    def test_duplicate_intake_reuses_same_immutable_record(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp) / "project"
            manager = IntakeManager(project)
            first = manager.accept(SUPPORTED)
            second = manager.accept(SUPPORTED)
            self.assertEqual(first.job_id, second.job_id)
            self.assertEqual(first.immutable_copy, second.immutable_copy)

    def test_full_pipeline_generates_and_executes_clean_wrapper(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            project = temp_path / "project"
            output = temp_path / "output"
            values = {
                "text": "hello",
                "mode": "reverse",
                "repeat": 2,
                "prefix": "X-",
                "uppercase": True,
                "tag": 1,
            }
            result = SynthesisPipeline(project).run(
                SUPPORTED,
                output,
                allow_help_probe=True,
                verification_values=values,
                expected_stdout="TAG:X-OLLEH\nTAG:X-OLLEH",
            )
            self.assertEqual(result.status, "PASS")
            self.assertTrue(result.package_zip.is_file())
            model = read_json(result.capability_model)
            self.assertEqual(model["truth_status"], "verified_bounded_help_surface")
            acceptance = read_json(result.package_directory / "verification" / "package_acceptance.json")
            self.assertEqual(acceptance["status"], "PASS")
            adapter_execution = acceptance["adapter_execution"]["result"]
            self.assertEqual(adapter_execution["returncode"], 0)
            self.assertIn("TAG:X-OLLEH", adapter_execution["stdout"])

    def test_generated_zip_has_customer_boundary_and_complete_acceptance(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            result = SynthesisPipeline(temp_path / "project").run(
                SUPPORTED,
                temp_path / "output",
                allow_help_probe=True,
                verification_values={"text": "abc", "mode": "plain", "repeat": 1, "prefix": "", "uppercase": False, "tag": 0},
                expected_stdout="abc",
            )
            with zipfile.ZipFile(result.package_zip) as archive:
                names = archive.namelist()
                self.assertTrue(any(name.endswith("package_acceptance.json") for name in names))
                self.assertFalse(any("russian_doll" in name.lower() for name in names))
                self.assertFalse(any("PROJECT_TRUTH" in name for name in names))
                self.assertFalse(any("__pycache__" in name for name in names))
                combined_text = "\n".join(archive.read(name).decode("utf-8", errors="ignore") for name in names)
                self.assertNotIn("/tmp/", combined_text)
                self.assertNotIn("/home/", combined_text)
                self.assertNotIn("/mnt/", combined_text)

    def test_generated_adapter_never_uses_shell(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            result = SynthesisPipeline(temp_path / "project").run(SUPPORTED, temp_path / "output")
            adapter = (result.package_directory / "application" / "generated_adapter" / "adapter.py").read_text(encoding="utf-8")
            self.assertIn("shell=False", adapter)
            self.assertNotIn("shell=True", adapter)

    def test_cli_model_omits_internal_absolute_source_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            result = SynthesisPipeline(temp_path / "project").run(SUPPORTED, temp_path / "output")
            model_text = result.capability_model.read_text(encoding="utf-8")
            self.assertNotIn(str(SUPPORTED.resolve()), model_text)
            self.assertIn(SUPPORTED.name, model_text)

    def test_checksums_cover_package_acceptance(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            result = SynthesisPipeline(temp_path / "project").run(SUPPORTED, temp_path / "output")
            checksums = (result.package_directory / "verification" / "checksums.sha256").read_text(encoding="utf-8")
            self.assertIn("verification/package_acceptance.json", checksums)

    def test_generated_rules_are_retained_with_selected_and_rejected_candidates(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            result = SynthesisPipeline(temp_path / "project").run(SUPPORTED, temp_path / "output")
            rules = read_json(result.package_directory / "application" / "verified_rules" / "verified_rules.json")["rules"]
            mode = next(item for item in rules if item["argument"] == "mode")
            self.assertEqual(mode["selected_control"], "choice_select")
            self.assertTrue(any(candidate["disposition"] == "rejected_lower_precedence" for candidate in mode["candidates"]))

    def test_capability_validator_rejects_shell_execution(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            result = SynthesisPipeline(temp_path / "project").run(SUPPORTED, temp_path / "output")
            model = read_json(result.capability_model)
            model["operations"][0]["execution"]["shell"] = True
            with self.assertRaises(VerificationError):
                validate_capability_model(model)

    def test_checksums_match_every_recorded_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            result = SynthesisPipeline(temp_path / "project").run(SUPPORTED, temp_path / "output")
            for line in (result.package_directory / "verification" / "checksums.sha256").read_text(encoding="utf-8").splitlines():
                digest, relative = line.split("  ", 1)
                self.assertEqual(sha256_file(result.package_directory / relative), digest)

    def test_two_parser_constructions_with_same_variable_name_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "two_parsers.py"
            source.write_text(
                "import argparse\n"
                "def one():\n    parser = argparse.ArgumentParser()\n    parser.add_argument('--one')\n    return parser.parse_args()\n"
                "def two():\n    parser = argparse.ArgumentParser()\n    parser.add_argument('--two')\n    return parser.parse_args()\n",
                encoding="utf-8",
            )
            with self.assertRaises(UnsupportedProgram):
                extract_argparse_spec(source)

    def test_optional_question_mark_nargs_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "optional_question.py"
            source.write_text(
                "import argparse\nparser = argparse.ArgumentParser()\nparser.add_argument('--value', nargs='?')\nargs = parser.parse_args()\n",
                encoding="utf-8",
            )
            with self.assertRaises(UnsupportedProgram):
                extract_argparse_spec(source)


if __name__ == "__main__":
    unittest.main()
