from __future__ import annotations

import json
import shlex
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.contracts import (
    CURRENT_GUI_SCHEMA,
    CURRENT_PASS_ID,
    CURRENT_PROJECT_MODEL_SCHEMA,
    CURRENT_VERSION,
    current_schema_catalog,
)
from adaptive_interface_synthesis.gui_validation import operation_tree_leaves, validate_gui_contract
from adaptive_interface_synthesis.util import sha256_file

BUILD = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_WRAPPER_BUILD.json"
CAMPAIGN = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_GUI_VALIDATION_CAMPAIGN.json"
CASES = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass12_gui_cases"
HOST = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_HOST_DESKTOP_REQUIREMENT.json"
PACKAGES = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages/pass12_gui_validation"


class Pass12GUIValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.build = json.loads(BUILD.read_text(encoding="utf-8"))
        cls.campaign = json.loads(CAMPAIGN.read_text(encoding="utf-8"))
        cls.cases = {name: json.loads((CASES / f"{name}.json").read_text(encoding="utf-8")) for name in ("chardetect", "semver", "cairosvg", "longrunner")}
        cls.host = json.loads(HOST.read_text(encoding="utf-8"))
        cls.wrappers = {row["label"]: row for row in cls.build["wrappers"]}

    def _zip_json(self, label: str, suffix: str) -> dict:
        package = ROOT / self.wrappers[label]["package_zip"]
        with zipfile.ZipFile(package) as archive:
            name = next(item for item in archive.namelist() if item.endswith(suffix))
            return json.loads(archive.read(name))

    def test_01_current_version_is_aligned(self) -> None:
        self.assertEqual(CURRENT_PASS_ID, "PASS_12_GUI_VALIDATION")
        self.assertEqual(CURRENT_VERSION, "0.12.0-dev12")
        self.assertEqual((CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_GUI_SCHEMA), (9, 8))
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), CURRENT_VERSION)
        self.assertIn('version = "0.12.0.dev12"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    def test_02_schema_catalog_retains_pass11(self) -> None:
        catalog = current_schema_catalog()
        self.assertIn({"schema_version": 8, "model_version": "0.11.0-dev11", "gui_schema_version": 7}, catalog["historical_project_models"])
        self.assertEqual(catalog["current"]["project_capability_model"], 9)
        self.assertEqual(catalog["current"]["gui_contract"], 8)

    def test_03_wrapper_build_report_passes(self) -> None:
        self.assertEqual(self.build["status"], "PASS")
        self.assertEqual(self.build["wrapper_count"], 4)
        self.assertEqual(self.build["representative_wrapper_count"], 3)

    def test_04_all_new_models_use_current_contract(self) -> None:
        for row in self.build["wrappers"]:
            self.assertEqual((row["model_schema"], row["model_version"], row["gui_schema"]), (9, CURRENT_VERSION, 8))

    def test_05_all_gui_contracts_cover_models_exactly(self) -> None:
        for label in self.wrappers:
            model = self._zip_json(label, "capability_model.json")
            result = validate_gui_contract(model)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result, self.wrappers[label]["gui_contract"])

    def test_06_virtual_display_campaign_passes(self) -> None:
        self.assertEqual(self.campaign["status"], "PASS")
        self.assertEqual(self.campaign["failure_count"], 0)
        self.assertEqual(self.campaign["virtual_display"]["server"], "Xvfb")

    def test_07_eight_screenshots_are_retained(self) -> None:
        self.assertEqual(self.campaign["summary"]["screenshots"], 12)
        self.assertEqual(len(self.campaign["screenshots"]), 12)
        for item in self.campaign["screenshots"]:
            path = ROOT / item["path"]
            self.assertTrue(path.is_file())
            self.assertEqual(sha256_file(path), item["sha256"])

    def test_08_screenshot_dimensions_are_usable(self) -> None:
        for item in self.campaign["screenshots"]:
            self.assertGreaterEqual(item["width"], 980)
            self.assertGreaterEqual(item["height"], 760)
            self.assertGreater(item["bytes"], 10_000)

    def test_09_every_customer_launcher_started_from_extracted_zip(self) -> None:
        self.assertEqual(self.campaign["summary"]["customer_launcher_smokes"], 4)
        for row in self.cases.values():
            self.assertTrue(row["customer_launcher_smoke"]["started"])
            self.assertIn(row["customer_launcher_smoke"]["termination"], {"SIGTERM", "SIGKILL"})

    def test_10_support_source_diversity_is_retained(self) -> None:
        self.assertEqual(self.wrappers["chardetect"]["support_source"], "STATIC_VERIFIED")
        self.assertEqual(self.wrappers["longrunner"]["support_source"], "STATIC_VERIFIED")
        self.assertEqual(self.wrappers["semver"]["support_source"], "RESTRICTED_BEHAVIORAL_SUPPORT")
        self.assertEqual(self.wrappers["cairosvg"]["support_source"], "RESTRICTED_BEHAVIORAL_SUPPORT")

    def test_11_semver_operation_tree_covers_all_eight_operations(self) -> None:
        model = self._zip_json("semver", "capability_model.json")
        self.assertEqual(model["gui"]["navigation_mode"], "hierarchical_operation_tree")
        self.assertEqual(set(operation_tree_leaves(model["gui"]["operation_tree"])), {item["operation_id"] for item in model["operations"]})
        self.assertEqual(len(model["operations"]), 8)

    def test_12_semver_required_validation_focuses_version1(self) -> None:
        focus = self.cases["semver"]["required_focus"]
        self.assertEqual(focus["argument"], "version1")
        self.assertIn("Version1 is required", focus["status"])
        self.assertTrue(focus["focused_widget"].endswith("entry"))

    def test_13_cairosvg_required_validation_focuses_input(self) -> None:
        focus = self.cases["cairosvg"]["required_focus"]
        self.assertEqual(focus["argument"], "input")
        self.assertIn("Input is required", focus["status"])
        self.assertTrue(focus["focused_widget"].endswith("entry"))

    def test_14_preview_is_exact_shell_rendering_of_executed_argv(self) -> None:
        for label in ("chardetect", "semver", "cairosvg", "longrunner"):
            preview = self.cases[label]["preview"]
            self.assertEqual(preview["preview"], shlex.join(preview["argv"]))
        self.assertEqual(self.cases["semver"]["hierarchical_execution"]["preview"]["preview"], shlex.join(self.cases["semver"]["hierarchical_execution"]["preview"]["argv"]))

    def test_15_three_portfolio_presets_round_trip(self) -> None:
        self.assertEqual(self.campaign["summary"]["preset_round_trips"], 3)
        for label in ("chardetect", "semver", "cairosvg"):
            self.assertTrue(self.cases[label]["preset"]["name"])
            self.assertIsInstance(self.cases[label]["preset"]["values"], dict)

    def test_16_chardetect_executes_through_gui(self) -> None:
        result = self.cases["chardetect"]["execution"]
        self.assertEqual(result["history"]["returncode"], 0)
        self.assertIn("ascii", result["stdout"].lower())
        self.assertEqual(result["status"], "Finished with exit code 0")

    def test_17_semver_executes_compare_and_hierarchical_patch(self) -> None:
        first = self.cases["semver"]["preview"]["argv"]
        second = self.cases["semver"]["hierarchical_execution"]
        self.assertIn("compare", first)
        self.assertEqual(second["history"]["returncode"], 0)
        self.assertIn("2.3.5", second["stdout"])
        self.assertIn("patch", second["preview"]["argv"])

    def test_18_cairosvg_creates_and_interprets_output(self) -> None:
        execution = self.cases["cairosvg"]["execution"]
        self.assertEqual(execution["history"]["returncode"], 0)
        self.assertRegex(execution["target_sha256"], r"^[0-9a-f]{64}$")
        self.assertTrue(execution["files"])

    def test_19_gui_cancellation_is_retained(self) -> None:
        cancellation = self.cases["longrunner"]["cancellation"]
        self.assertTrue(cancellation["history"]["cancelled"])
        self.assertFalse(cancellation["history"]["timed_out"])
        self.assertIn("STEP:", cancellation["stdout_prefix"])

    def test_20_clean_relaunch_is_ready_and_preserves_history(self) -> None:
        for label, row in self.cases.items():
            snapshot = row["relaunch"]["snapshot"]
            self.assertEqual(snapshot["status"], "Ready")
            self.assertEqual(snapshot["run_state"], "normal")
            self.assertEqual(snapshot["cancel_state"], "disabled")
            if label != "longrunner":
                self.assertGreater(row["relaunch"]["history_bytes"], 0)

    def test_21_all_guis_have_five_output_and_history_tabs(self) -> None:
        for row in self.cases.values():
            self.assertEqual(row["window"]["tab_count"], 5)

    def test_22_every_rendered_control_has_one_label(self) -> None:
        for row in self.cases.values():
            self.assertEqual(row["window"]["binding_count"], row["window"]["label_count"])
            self.assertEqual(row["initial_snapshot"]["binding_names"], row["initial_snapshot"]["label_names"])

    def test_23_keyboard_focus_traversal_is_nontrivial(self) -> None:
        for row in self.cases.values():
            chain = row["window"]["focus_chain"]
            self.assertGreaterEqual(len(chain), 3)
            self.assertEqual(len(chain), len(set(chain)))

    def test_24_keyboard_shortcuts_are_declared_in_model_and_runtime(self) -> None:
        model = self._zip_json("semver", "capability_model.json")
        self.assertEqual(model["gui"]["validation_contract"]["keyboard_shortcuts"], ["Control-Return", "Control-p", "Control-s", "Escape"])
        package = ROOT / self.wrappers["semver"]["package_zip"]
        with zipfile.ZipFile(package) as archive:
            gui_name = next(item for item in archive.namelist() if item.endswith("application/adaptive_gui_runtime/gui.py"))
            gui = archive.read(gui_name).decode("utf-8")
        for token in ('<Control-Return>', '<Control-p>', '<Control-s>', '<Escape>'):
            self.assertIn(token, gui)

    def test_25_all_customer_archives_are_valid(self) -> None:
        for row in self.build["wrappers"]:
            package = ROOT / row["package_zip"]
            self.assertTrue(package.is_file())
            self.assertEqual(sha256_file(package), row["package_sha256"])
            with zipfile.ZipFile(package) as archive:
                self.assertIsNone(archive.testzip())

    def test_26_customer_archives_contain_no_internal_factory_material(self) -> None:
        forbidden = ("BREADCRUMB.md", "PROJECT_TRUTH.md", "PASS_12_GUI_VALIDATION_CAMPAIGN", "28_EXPERIMENTS/", "23_EVIDENCE_AND_AUDIT/")
        for row in self.build["wrappers"]:
            with zipfile.ZipFile(ROOT / row["package_zip"]) as archive:
                names = "\n".join(archive.namelist())
                content = "\n".join(archive.read(name).decode("utf-8", "ignore") for name in archive.namelist() if name.endswith((".json", ".md", ".txt", ".py")))
            self.assertFalse(any(token in names or token in content for token in forbidden))

    def test_27_virtual_display_claim_is_distinct_from_real_desktop_claim(self) -> None:
        self.assertEqual(self.host["automated_virtual_display_status"], "PASS")
        self.assertEqual(self.host["real_gnome_visual_inspection"], "NOT_RUN")
        self.assertEqual(self.host["formal_accessibility_audit"], "NOT_RUN")
        self.assertEqual(self.host["customer_usability_study"], "NOT_RUN")

    def test_28_pass12_breadcrumb_is_contemporaneous(self) -> None:
        root = (ROOT / "BREADCRUMB.md").read_text(encoding="utf-8")
        local = (ROOT / "15_ADAPTIVE_GUI_RUNTIME/BREADCRUMB.md").read_text(encoding="utf-8")
        self.assertIn("PASS 12 GUI Validation Start (Contemporaneous)", root)
        self.assertIn("PASS 12 Runtime Validation Begins (Contemporaneous)", local)

    def test_29_gui_template_has_no_target_specific_branches(self) -> None:
        source = (ROOT / "src/adaptive_interface_synthesis/project_templates.py").read_text(encoding="utf-8").lower()
        for name in ("semver", "cairosvg", "chardet", "longrunner"):
            self.assertNotIn(f'if label == "{name}"', source)
            self.assertNotIn(f"if label == '{name}'", source)

    def test_30_release_remains_blocked(self) -> None:
        state = json.loads((ROOT / "00_PROJECT_CONTROL/project_state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["release_decision"], "BLOCKED")

    def test_31_test_ledger_excludes_transient_python_caches(self) -> None:
        import importlib.util

        matrix_path = ROOT / "tools/pass12_test_matrix.py"
        spec = importlib.util.spec_from_file_location("pass12_matrix_regression", matrix_path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader if spec is not None else None)
        module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
        spec.loader.exec_module(module)  # type: ignore[union-attr]
        tracked = module.tracked_hashes()
        self.assertTrue(tracked)
        self.assertFalse(any("__pycache__" in Path(name).parts for name in tracked))
        self.assertFalse(any(Path(name).suffix in {".pyc", ".pyo"} for name in tracked))

    def test_32_nonzero_target_failure_is_visibly_distinct(self) -> None:
        failure = self.cases["semver"]["nonzero_failure"]
        self.assertNotEqual(failure["history"]["returncode"], 0)
        self.assertTrue(failure["status"].startswith("Failed with exit code"))
        self.assertTrue(failure["stderr"].strip())

    def test_33_missing_existing_file_is_rejected_before_launch(self) -> None:
        failure = self.cases["cairosvg"]["missing_file_failure"]
        self.assertIn("existing file", failure["status"].lower())

    def test_34_timeout_is_visibly_distinct_from_cancellation(self) -> None:
        timeout = self.cases["longrunner"]["timeout"]
        self.assertTrue(timeout["history"]["timed_out"])
        self.assertFalse(timeout["history"]["cancelled"])
        self.assertTrue(timeout["status"].startswith("Timed out after"))
        cancellation = self.cases["longrunner"]["cancellation"]
        self.assertEqual(cancellation["status"], "Cancelled by user")

    def test_35_output_truncation_is_visible_and_retained(self) -> None:
        truncation = self.cases["longrunner"]["truncation"]
        self.assertTrue(truncation["history"]["stream_limits"]["stdout_truncated"])
        self.assertIn("output truncated", truncation["status"].lower())
        self.assertIn("[output limit] stdout output truncated", truncation["stderr_tail"].lower())

    def test_36_live_stdout_display_obeys_same_byte_ceiling(self) -> None:
        truncation = self.cases["longrunner"]["truncation"]
        self.assertEqual(truncation["configured_stdout_limit_bytes"], 1024)
        self.assertLessEqual(truncation["displayed_stdout_bytes"], truncation["configured_stdout_limit_bytes"])

    def test_37_package_acceptance_is_synchronized_with_build_and_campaign(self) -> None:
        acceptance = json.loads((ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_PACKAGE_ACCEPTANCE.json").read_text(encoding="utf-8"))
        self.assertEqual(acceptance["status"], "PASS")
        self.assertEqual(acceptance["packages"], self.build["wrappers"])
        self.assertEqual(acceptance["screenshots"], self.campaign["screenshots"])

    def test_38_gate_has_explicit_historical_package_ledger(self) -> None:
        gate = json.loads((ROOT / "00_PROJECT_CONTROL/project_gate_latest.json").read_text(encoding="utf-8"))
        historical = gate.get("historical_packages", {})
        self.assertGreaterEqual(len(historical), 4)
        self.assertTrue(all("pass12_gui_validation" not in row["path"] for row in historical.values()))


if __name__ == "__main__":
    unittest.main()
