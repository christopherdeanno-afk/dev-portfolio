from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "29_DATASETS_AND_CORPORA/pass08_external_distributions"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_08_EXTERNAL_CORPUS_CAMPAIGN.json"
PACKAGES = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages"
sys.path.insert(0, str(ROOT / "src"))

from adaptive_interface_synthesis.errors import UnsupportedProgram
from adaptive_interface_synthesis.project_capability import build_project_capability_model, upgrade_model_for_pass07, upgrade_model_for_pass08
from adaptive_interface_synthesis.project_discovery import extract_project_argparse
from adaptive_interface_synthesis.project_identification import identify_project
from adaptive_interface_synthesis.project_verification import probe_project_help


def payload(slug: str) -> Path:
    return CORPUS / slug / "payload"


def sha256(path: Path) -> str:
    h = hashlib.sha256(path.read_bytes())
    return h.hexdigest()


class Pass08ExternalCorpusExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_01_identifies_single_wheel_console_script(self) -> None:
        identity = identify_project(payload("chardet_5_2_0"))
        self.assertEqual(identity["launch"]["display_command"], "chardetect")
        self.assertEqual(identity["distribution"]["layout"], "wheel_distribution")

    def test_02_retains_dependency_contract(self) -> None:
        identity = identify_project(payload("markdown_it_py_4_2_0"))
        self.assertEqual(identity["dependency_contract"]["mode"], "host_environment_required")
        self.assertTrue(any("mdurl" in item for item in identity["dependency_contract"]["requires_dist"]))
        self.assertFalse(identity["dependency_contract"]["bundled_by_wrapper"])

    def test_03_multiple_entry_points_fail_without_selection(self) -> None:
        with self.assertRaises(UnsupportedProgram) as caught:
            identify_project(payload("mrcfile_1_5_4"))
        self.assertTrue(caught.exception.details["selection_required"])

    def test_04_explicit_entry_point_selection_is_exact(self) -> None:
        identity = identify_project(payload("mrcfile_1_5_4"), entry_point="mrcfile-header")
        self.assertEqual(identity["launch"]["callable"], "print_headers")

    def test_05_unknown_entry_point_fails_closed(self) -> None:
        with self.assertRaises(UnsupportedProgram):
            identify_project(payload("mrcfile_1_5_4"), entry_point="missing")

    def test_06_filetype_maps_to_path(self) -> None:
        source = payload("chardet_5_2_0")
        spec = extract_project_argparse(source, identify_project(source))
        argument = spec.operations[0].parser.arguments[0]
        self.assertEqual(argument.value_type, "path")
        self.assertIn("argparse_FileType_mapped_to_path", " ".join(spec.evidence))

    def test_07_store_const_flags_have_distinct_controls(self) -> None:
        source = payload("idna_3_17")
        spec = extract_project_argparse(source, identify_project(source))
        actions = {item.name: item.action for item in spec.operations[0].parser.arguments}
        self.assertEqual(actions["encode"], "store_const")
        self.assertEqual(actions["decode"], "store_const")

    def test_08_runtime_default_is_preserved_by_omission(self) -> None:
        source = payload("unidecode_1_4_0")
        spec = extract_project_argparse(source, identify_project(source))
        encoding = next(item for item in spec.operations[0].parser.arguments if item.name == "encoding")
        self.assertIsNone(encoding.default)
        self.assertIn("runtime_default_preserved_by_omission", " ".join(spec.evidence))

    def test_09_version_action_is_not_a_user_control(self) -> None:
        source = payload("url_normalize_3_0_0")
        spec = extract_project_argparse(source, identify_project(source))
        self.assertNotIn("version", {item.name for item in spec.operations[0].parser.arguments})
        self.assertIn("version_action_omitted", " ".join(spec.evidence))

    def test_10_explicit_parse_args_argv_is_supported(self) -> None:
        source = payload("send2trash_2_1_0")
        spec = extract_project_argparse(source, identify_project(source))
        self.assertTrue(spec.parse_args_observed)
        self.assertEqual(spec.operations[0].parser.arguments[0].nargs, "+")

    def test_11_optional_positional_mutex_is_supported(self) -> None:
        source = payload("websockets_16_0")
        spec = extract_project_argparse(source, identify_project(source))
        group = spec.operations[0].parser.mutually_exclusive_groups[0]
        self.assertEqual(set(group.member_names), {"version", "uri"})

    def test_12_dependency_bearing_help_uses_host_runtime(self) -> None:
        source = payload("markdown_it_py_4_2_0")
        identity = identify_project(source)
        spec = extract_project_argparse(source, identity)
        result = probe_project_help(source, identity, spec)
        self.assertEqual(result["status"], "PASS")

    def test_13_nested_subcommands_still_fail_closed(self) -> None:
        source = payload("semver_3_0_4")
        with self.assertRaisesRegex(UnsupportedProgram, "Nested subcommands"):
            extract_project_argparse(source, identify_project(source))

    def test_14_custom_parser_subclass_still_fails_closed(self) -> None:
        source = payload("json5_0_14_0")
        with self.assertRaisesRegex(UnsupportedProgram, "No statically reachable"):
            extract_project_argparse(source, identify_project(source))

    def test_15_unresolved_dynamic_choices_still_fail_closed(self) -> None:
        source = payload("cairosvg_2_8_2")
        with self.assertRaisesRegex(UnsupportedProgram, "choices must resolve"):
            extract_project_argparse(source, identify_project(source))

    def test_16_campaign_counts_are_exact(self) -> None:
        self.assertEqual(self.report["status"], "PASS")
        self.assertEqual((self.report["external_distribution_count"], self.report["entry_point_attempt_count"]), (11, 13))
        self.assertEqual((self.report["accepted_wrapper_count"], self.report["rejected_attempt_count"]), (9, 4))
        self.assertEqual((self.report["useful_execution_count"], self.report["safe_build_only_count"]), (8, 1))

    def test_17_every_external_payload_remained_immutable(self) -> None:
        self.assertTrue(all(item["source_immutable"] for item in self.report["results"]))
        self.assertTrue(all(item["source_tree_before"] == item["source_tree_after"] for item in self.report["results"]))

    def test_18_all_accepted_packages_exist_with_retained_hashes(self) -> None:
        for item in self.report["accepted"]:
            path = ROOT / item["package_zip"]
            self.assertTrue(path.is_file(), path)
            self.assertEqual(sha256(path), item["package_sha256"])
            with zipfile.ZipFile(path) as archive:
                self.assertIsNone(archive.testzip())

    def test_19_customer_model_has_pass08_dependency_boundary(self) -> None:
        path = PACKAGES / "PASS_08_markdown-it-py_markdown-it-adaptive-wrapper.zip"
        with zipfile.ZipFile(path) as archive:
            name = next(item for item in archive.namelist() if item.endswith("/application/capability_model/capability_model.json"))
            model = json.loads(archive.read(name))
            self.assertEqual((model["schema_version"], model["model_version"], model["gui"]["schema_version"]), (5, "0.8.0-dev8", 4))
            self.assertFalse(model["program"]["dependency_contract"]["bundled_by_wrapper"])
            self.assertFalse(model["external_distribution_policy"]["foreign_source_mutation_allowed"])
            self.assertFalse(any("russian_doll" in member.lower() for member in archive.namelist()))

    def test_20_cli_exposes_entry_point_selection_and_pass08_version(self) -> None:
        completed = subprocess.run([sys.executable, "-m", "adaptive_interface_synthesis", "synthesize-project", "--help"], cwd=ROOT, env={**dict(), "PYTHONPATH": "src", "PYTHONDONTWRITEBYTECODE": "1"}, text=True, capture_output=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("--entry-point", completed.stdout)
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), "0.12.0-dev12")


if __name__ == "__main__":
    unittest.main()
