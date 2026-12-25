from __future__ import annotations

import json
import os
import stat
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

from adaptive_interface_synthesis.errors import IntakeRejected, UnsupportedProgram
from adaptive_interface_synthesis.project_discovery import extract_project_argparse
from adaptive_interface_synthesis.project_identification import identify_project
from adaptive_interface_synthesis.project_intake import ProjectIntakeManager
from adaptive_interface_synthesis.project_pipeline import ProjectSynthesisPipeline
from adaptive_interface_synthesis.project_verification import probe_project_help
from adaptive_interface_synthesis.util import sha256_file

FIXTURES = ROOT / "27_FIXTURE_PROGRAMS" / "pass06_real_projects"
FILEFORGE = FIXTURES / "fileforge"
JSONSMITH = FIXTURES / "jsonsmith"
DIRREPORT = FIXTURES / "dirreport"
SELECTOR = FIXTURES / "selector"
TEXTBATCH = FIXTURES / "textbatch"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def fileforge_cases() -> list[dict]:
    return [
        {
            "operation_id": "transform",
            "workspace_files": {"input.txt": "hello world"},
            "values": {"input": "$WORKSPACE/input.txt", "output": "$WORKSPACE/output.txt", "mode": "upper", "tag": ["X"]},
            "expected_stdout": "WROTE:output.txt",
            "expected_created": ["output.txt"],
        },
        {
            "operation_id": "inspect",
            "workspace_files": {"input.txt": "abc"},
            "values": {"input": "$WORKSPACE/input.txt", "json": True},
            "expected_stdout": '"bytes": 3',
        },
    ]


class Pass06RealProjectIngestionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="ais-pass06-tests-")
        cls.temp_root = Path(cls.temp.name)
        cls.project_root = cls.temp_root / "factory"
        cls.output_root = cls.temp_root / "output"
        cls.result = ProjectSynthesisPipeline(cls.project_root).run(
            FILEFORGE,
            cls.output_root,
            allow_help_probe=True,
            verification_cases=fileforge_cases(),
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_pyproject_console_script_is_identified(self) -> None:
        identity = identify_project(FILEFORGE)
        self.assertEqual(identity["launch"]["kind"], "console_script_callable")
        self.assertEqual(identity["launch"]["module"], "fileforge.cli")
        self.assertEqual(identity["launch"]["pythonpath_root"], "src")

    def test_setup_cfg_console_script_is_identified(self) -> None:
        identity = identify_project(DIRREPORT)
        self.assertEqual(identity["launch"]["display_command"], "dirreport")
        self.assertEqual(identity["entrypoint_source"], "src/dirreport/cli.py")

    def test_package_main_is_identified(self) -> None:
        identity = identify_project(JSONSMITH)
        self.assertEqual(identity["launch"]["kind"], "python_module")
        self.assertEqual(identity["launch"]["module"], "jsonsmith")

    def test_multifile_helpers_and_subcommands_are_traced(self) -> None:
        identity = identify_project(FILEFORGE)
        spec = extract_project_argparse(FILEFORGE, identity)
        self.assertEqual([item.operation_id for item in spec.operations], ["transform", "inspect"])
        self.assertIn("src/fileforge/commands.py", spec.source_files)
        transform = spec.operations[0]
        self.assertEqual([item.name for item in transform.parser.arguments], ["input", "output", "mode", "tag"])
        self.assertEqual(transform.parser.arguments[-1].action, "append")

    def test_root_operation_without_subcommands_is_supported(self) -> None:
        identity = identify_project(JSONSMITH)
        spec = extract_project_argparse(JSONSMITH, identity)
        self.assertEqual(len(spec.operations), 1)
        self.assertEqual(spec.operations[0].operation_id, "root")
        self.assertEqual([item.name for item in spec.operations[0].parser.arguments], ["input", "pretty"])

    def test_argument_groups_and_mutex_relationships_are_preserved(self) -> None:
        identity = identify_project(SELECTOR)
        spec = extract_project_argparse(SELECTOR, identity)
        operation = spec.operations[0]
        self.assertEqual(operation.operation_id, "choose")
        self.assertEqual(len(operation.parser.argument_groups), 1)
        self.assertEqual(len(operation.parser.mutually_exclusive_groups), 1)
        self.assertTrue(operation.parser.mutually_exclusive_groups[0].required)
        self.assertEqual(operation.parser.mutually_exclusive_groups[0].member_names, ["text", "file"])

    def test_dynamic_plugin_commands_fail_closed(self) -> None:
        source = FIXTURES / "dynamic_plugins"
        with self.assertRaises(UnsupportedProgram) as context:
            extract_project_argparse(source, identify_project(source))
        self.assertIn("Dynamic loop", str(context.exception))

    def test_ambiguous_entrypoints_fail_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            identify_project(FIXTURES / "ambiguous")

    def test_directory_intake_preserves_tree_and_read_only_original(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            receipt = ProjectIntakeManager(Path(temp) / "factory").accept(FILEFORGE)
            immutable = Path(receipt.immutable_copy)
            self.assertEqual(receipt.input_kind, "directory")
            self.assertGreaterEqual(receipt.source_file_count, 4)
            self.assertTrue((immutable / "pyproject.toml").is_file())
            self.assertEqual((immutable / "pyproject.toml").stat().st_mode & 0o222, 0)

    def test_zip_intake_matches_directory_tree_digest(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_root = Path(temp)
            archive = temp_root / "fileforge.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
                for path in sorted(FILEFORGE.rglob("*")):
                    if path.is_file():
                        handle.write(path, Path("fileforge") / path.relative_to(FILEFORGE))
            manager = ProjectIntakeManager(temp_root / "factory")
            directory_receipt = manager.accept(FILEFORGE)
            zip_receipt = manager.accept(archive)
            self.assertEqual(zip_receipt.input_kind, "zip")
            self.assertEqual(zip_receipt.source_tree_sha256, directory_receipt.source_tree_sha256)

    def test_zip_traversal_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "unsafe.zip"
            with zipfile.ZipFile(archive, "w") as handle:
                handle.writestr("../escape.py", "print('bad')")
            with self.assertRaises(IntakeRejected):
                ProjectIntakeManager(Path(temp) / "factory").accept(archive)

    def test_static_discovery_does_not_import_project(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "marker_project"
            marker = Path(temp) / "imported.txt"
            (root / "src/marker").mkdir(parents=True)
            (root / "pyproject.toml").write_text('[project]\nname="marker"\nversion="0.1"\n[project.scripts]\nmarker="marker.cli:main"\n', encoding="utf-8")
            (root / "src/marker/__init__.py").write_text("", encoding="utf-8")
            (root / "src/marker/cli.py").write_text(
                "import argparse\n"
                f"open({str(marker)!r}, 'w').write('imported')\n"
                "def main():\n"
                "    parser = argparse.ArgumentParser()\n"
                "    parser.add_argument('--value')\n"
                "    parser.parse_args()\n",
                encoding="utf-8",
            )
            identity = identify_project(root)
            extract_project_argparse(root, identity)
            self.assertFalse(marker.exists())

    def test_runtime_help_reconciles_root_and_operations(self) -> None:
        identity = identify_project(FILEFORGE)
        spec = extract_project_argparse(FILEFORGE, identity)
        report = probe_project_help(FILEFORGE, identity, spec)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["operation_count"], 2)
        self.assertTrue(all(not item["missing_argument_tokens"] for item in report["operations"]))

    def test_pipeline_generates_real_multi_operation_wrapper(self) -> None:
        self.assertEqual(self.result.status, "PASS")
        model = read_json(self.result.capability_model)
        self.assertEqual(model["model_version"], "0.6.0-dev6")
        self.assertEqual(model["truth_status"], "verified_project_help_surface")
        self.assertEqual([item["operation_id"] for item in model["operations"]], ["transform", "inspect"])
        self.assertEqual(model["operations"][0]["arguments"][0]["path_semantics"], "existing_file")
        self.assertEqual(model["operations"][0]["arguments"][1]["path_semantics"], "new_file")

    def test_adapter_executes_and_detects_generated_output(self) -> None:
        acceptance = read_json(self.result.package_directory / "verification/package_acceptance.json")
        transform = acceptance["execution_cases"][0]["result"]
        self.assertEqual(transform["returncode"], 0)
        self.assertIn("output.txt", transform["workspace_changes"]["created"])
        self.assertIn("WROTE:output.txt", transform["stdout"])
        self.assertTrue(all("/tmp/" not in str(token) for token in transform["argv"]))

    def test_gui_contract_is_reusable_and_multi_operation(self) -> None:
        gui = read_json(self.result.package_directory / "application/adaptive_gui_runtime/gui_contract.json")
        source = (self.result.package_directory / "application/adaptive_gui_runtime/gui.py").read_text(encoding="utf-8")
        self.assertEqual(gui["layout"], "operation_sidebar_with_sectioned_form")
        self.assertEqual(len(gui["operations"]), 2)
        self.assertIn("Combobox", source)
        self.assertIn("Workspace changes", source)
        self.assertNotIn("fileforge", source.lower())

    def test_customer_package_contains_project_but_no_factory_material(self) -> None:
        package = self.result.package_directory
        self.assertTrue((package / "application/original_program/src/fileforge/commands.py").is_file())
        self.assertEqual((package / "application/original_program/src/fileforge/commands.py").stat().st_mode & 0o222, 0)
        with zipfile.ZipFile(self.result.package_zip) as handle:
            names = handle.namelist()
            combined = "\n".join(handle.read(name).decode("utf-8", errors="ignore") for name in names if not name.endswith("/"))
            self.assertIsNone(handle.testzip())
        for forbidden in ("PROJECT_TRUTH.md", "russian_doll_config.json", "candidate_evaluations", '"retained_counterexamples"'):
            self.assertNotIn(forbidden, combined)

    def test_project_package_is_byte_reproducible(self) -> None:
        second_factory = self.temp_root / "factory-two"
        second_output = self.temp_root / "output-two"
        second = ProjectSynthesisPipeline(second_factory).run(FILEFORGE, second_output, allow_help_probe=True, verification_cases=fileforge_cases())
        self.assertEqual(sha256_file(self.result.package_zip), sha256_file(second.package_zip))
        self.assertEqual(self.result.package_zip.read_bytes(), second.package_zip.read_bytes())

    def test_python_module_project_executes(self) -> None:
        result = ProjectSynthesisPipeline(self.temp_root / "json-factory").run(
            JSONSMITH,
            self.temp_root / "json-output",
            allow_help_probe=True,
            verification_cases=[{
                "operation_id": "root",
                "workspace_files": {"data.json": '{"b": 2, "a": 1}'},
                "values": {"input": "$WORKSPACE/data.json", "pretty": True},
                "expected_stdout": '"count": 2',
            }],
        )
        acceptance = read_json(result.package_directory / "verification/package_acceptance.json")
        self.assertEqual(acceptance["execution_cases"][0]["result"]["returncode"], 0)

    def test_setup_cfg_project_executes_and_detects_report(self) -> None:
        result = ProjectSynthesisPipeline(self.temp_root / "dir-factory").run(
            DIRREPORT,
            self.temp_root / "dir-output",
            allow_help_probe=True,
            verification_cases=[{
                "operation_id": "scan",
                "workspace_files": {"data/a.txt": "a", "data/b.txt": "b"},
                "values": {"directory": "$WORKSPACE/data", "output": "$WORKSPACE/report.json"},
                "expected_stdout": "FILES:2",
                "expected_created": ["report.json"],
            }],
        )
        acceptance = read_json(result.package_directory / "verification/package_acceptance.json")
        self.assertIn("report.json", acceptance["execution_cases"][0]["result"]["workspace_changes"]["created"])

    def test_cli_exposes_real_project_lane(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-m", "adaptive_interface_synthesis", "--help"],
            cwd=ROOT,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": "src"},
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("synthesize-project", completed.stdout)

    def test_pass06_version_contract(self) -> None:
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), "0.12.0-dev12")
        self.assertIn('version = "0.12.0.dev12"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
