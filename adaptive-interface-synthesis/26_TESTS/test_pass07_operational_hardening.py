from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.autonomous_probes import execute_autonomous_probes, plan_autonomous_probes
from adaptive_interface_synthesis.component_registry import component_registry
from adaptive_interface_synthesis.execution_supervisor import ExecutionPolicy, ExecutionSession, append_execution_history, run_supervised
from adaptive_interface_synthesis.operational_pipeline import OperationalProjectSynthesisPipeline
from adaptive_interface_synthesis.output_interpretation import classify_file, classify_text, interpret_execution
from adaptive_interface_synthesis.util import sha256_file, stable_environment

FIXTURES = ROOT / "27_FIXTURE_PROGRAMS" / "pass06_real_projects"
FILEFORGE = FIXTURES / "fileforge"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class Pass07ExecutionSupervisorTests(unittest.TestCase):
    def test_live_stdout_arrives_before_process_completion(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            script = root / "stream.py"
            script.write_text("import time\nprint('FIRST', flush=True)\ntime.sleep(0.35)\nprint('SECOND', flush=True)\n", encoding="utf-8")
            session = ExecutionSession([sys.executable, str(script)], cwd=root, env=stable_environment(), policy=ExecutionPolicy(timeout_seconds=3)).start()
            saw_first = False
            deadline = time.monotonic() + 1.5
            while time.monotonic() < deadline and session.process is not None and session.process.poll() is None:
                for event in session.poll_events():
                    if event.get("kind") == "stream" and "FIRST" in event.get("text", ""):
                        saw_first = True
                if saw_first:
                    break
                time.sleep(0.01)
            self.assertTrue(saw_first)
            self.assertIsNone(session.process.poll())
            result = session.wait()
            self.assertEqual(result["returncode"], 0)
            self.assertIn("SECOND", result["stdout"])

    def test_output_is_bounded_and_truncation_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            script = root / "noisy.py"
            script.write_text("import sys\nsys.stdout.write('A'*5000)\nsys.stderr.write('B'*4000)\n", encoding="utf-8")
            result = run_supervised(
                [sys.executable, str(script)], cwd=root, env=stable_environment(), workspace_root=root,
                policy=ExecutionPolicy(timeout_seconds=3, max_stdout_bytes=1024, max_stderr_bytes=1200),
            )
            self.assertEqual(len(result["stdout"].encode()), 1024)
            self.assertEqual(len(result["stderr"].encode()), 1200)
            self.assertTrue(result["streams"]["stdout"]["truncated"])
            self.assertEqual(result["streams"]["stdout"]["observed_bytes"], 5000)
            self.assertEqual(result["streams"]["stderr"]["observed_bytes"], 4000)

    def test_timeout_terminates_posix_process_group(self) -> None:
        if os.name != "posix":
            self.skipTest("POSIX process groups required")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sentinel = root / "child-finished.txt"
            script = root / "parent.py"
            child_code = f"import time; time.sleep(1.2); open({str(sentinel)!r}, 'w').write('bad')"
            script.write_text(
                "import subprocess, sys, time\n"
                f"subprocess.Popen([sys.executable, '-c', {child_code!r}])\n"
                "print('spawned', flush=True)\ntime.sleep(10)\n",
                encoding="utf-8",
            )
            result = run_supervised(
                [sys.executable, str(script)], cwd=root, env=stable_environment(), workspace_root=root,
                policy=ExecutionPolicy(timeout_seconds=0.25, terminate_grace_seconds=0.2),
            )
            time.sleep(1.4)
            self.assertTrue(result["timed_out"])
            self.assertTrue(result["termination"]["terminate_sent"])
            self.assertFalse(sentinel.exists())

    def test_user_cancel_escalates_and_returns(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            script = root / "ignore.py"
            script.write_text(
                "import signal,time\nsignal.signal(signal.SIGTERM, lambda *_: None)\nprint('ready', flush=True)\ntime.sleep(30)\n",
                encoding="utf-8",
            )
            session = ExecutionSession(
                [sys.executable, str(script)], cwd=root, env=stable_environment(), workspace_root=root,
                policy=ExecutionPolicy(timeout_seconds=5, terminate_grace_seconds=0.15),
            ).start()
            ready = False
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline and not ready:
                for event in session.poll_events():
                    ready = ready or (event.get("kind") == "stream" and "ready" in event.get("text", ""))
                time.sleep(0.01)
            self.assertTrue(ready)
            self.assertTrue(session.cancel())
            result = session.wait()
            self.assertTrue(result["cancelled"])
            self.assertTrue(result["termination"]["kill_sent"])

    def test_workspace_changes_are_detected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "old.txt").write_text("old", encoding="utf-8")
            script = root / "changes.py"
            script.write_text("from pathlib import Path\nPath('old.txt').write_text('new')\nPath('created.json').write_text('{}')\n", encoding="utf-8")
            result = run_supervised([sys.executable, str(script)], cwd=root, env=stable_environment(), workspace_root=root, policy=ExecutionPolicy(timeout_seconds=3))
            self.assertIn("created.json", result["workspace_changes"]["created"])
            self.assertIn("old.txt", result["workspace_changes"]["modified"])

    def test_execution_history_is_bounded(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "history.json"
            for index in range(5):
                append_execution_history(path, {"index": index}, limit=3)
            self.assertEqual([row["index"] for row in read_json(path)], [2, 3, 4])


class Pass07OutputInterpretationTests(unittest.TestCase):
    def test_json_text_is_structured(self) -> None:
        record = classify_text('{"a": 1}')
        self.assertEqual(record["renderer"], "json_tree")
        self.assertEqual(record["preview"], {"a": 1})

    def test_traceback_text_uses_traceback_viewer(self) -> None:
        record = classify_text("Traceback (most recent call last):\n  File 'x.py'\nValueError: bad\n")
        self.assertEqual(record["kind"], "traceback")

    def test_csv_file_uses_table_renderer(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "result.csv"
            path.write_text("name,value\na,1\nb,2\n", encoding="utf-8")
            record = classify_file(path)
            self.assertEqual(record["renderer"], "table_viewer")
            self.assertEqual(record["headers"], ["name", "value"])

    def test_binary_file_falls_back_to_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "result.bin"
            path.write_bytes(b"\x00\x01\x02")
            record = classify_file(path)
            self.assertEqual(record["renderer"], "file_metadata")

    def test_execution_interpretation_lists_generated_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "result.json").write_text('{"ok": true}', encoding="utf-8")
            result = {"stdout": "done\n", "stderr": "", "workspace_changes": {"created": ["result.json"], "modified": [], "deleted": []}}
            interpreted = interpret_execution(result, root)
            self.assertEqual(interpreted["files"][0]["renderer"], "json_tree")
            self.assertEqual(interpreted["unknown_output_fallback"], "raw_text_and_file_metadata")


class Pass07OperationalPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="ais-pass07-tests-")
        cls.temp_root = Path(cls.temp.name)
        cls.factory = cls.temp_root / "factory"
        cls.output = cls.temp_root / "output"
        cls.result = OperationalProjectSynthesisPipeline(cls.factory).run(
            FILEFORGE,
            cls.output,
            allow_help_probe=True,
            allow_autonomous_probe=True,
            require_autonomous_target_success=True,
        )
        cls.model = read_json(cls.result.capability_model)
        cls.acceptance = read_json(cls.result.package_directory / "verification/package_acceptance.json")
        cls.evidence = read_json(cls.result.evidence_report)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_model_has_operational_runtime_contract(self) -> None:
        self.assertEqual(self.model["schema_version"], 4)
        self.assertEqual(self.model["model_version"], "0.7.0-dev7")
        self.assertTrue(self.model["runtime_policy"]["live_streaming"])
        self.assertEqual(self.model["output_interpretation"]["executes_output_files"], False)
        self.assertEqual(self.model["truth_status"], "autonomously_verified_bounded_project_surface")

    def test_autonomous_probe_plan_is_derived_from_model(self) -> None:
        plan = plan_autonomous_probes(self.model)
        kinds = {row["kind"] for row in plan["probes"]}
        self.assertIn("target_minimum_valid", kinds)
        self.assertIn("adapter_rejection", kinds)
        self.assertIn("adapter_deterministic_build", kinds)
        self.assertEqual(plan["operation_count"], 2)

    def test_autonomous_probe_report_passes_without_manual_cases(self) -> None:
        report = self.evidence["autonomous_probes"]
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["summary"]["failed"], 0)
        self.assertEqual(report["summary"]["target_minimum_successes"], 2)
        self.assertGreaterEqual(report["summary"]["adapter_rejection_probes"], 4)

    def test_customer_package_contains_shared_runtime(self) -> None:
        package = self.result.package_directory
        self.assertTrue((package / "application/runtime/execution_supervisor.py").is_file())
        self.assertTrue((package / "application/runtime/output_interpretation.py").is_file())
        registry = read_json(package / "application/adaptive_gui_runtime/component_registry.json")
        self.assertIn("json_tree", registry["output_renderers"])
        self.assertIn("scrollable_form", registry["layout_capabilities"])

    def test_gui_source_uses_live_session_scrollable_form_and_presets(self) -> None:
        source = (self.result.package_directory / "application/adaptive_gui_runtime/gui.py").read_text(encoding="utf-8")
        for token in ("ExecutionSession", "ScrollableForm", "Save preset", "Live stdout", "Structured result", "Workspace changes"):
            self.assertIn(token, source)
        self.assertNotIn("subprocess.Popen", source)

    def test_adapter_uses_shared_supervisor_and_output_interpreter(self) -> None:
        source = (self.result.package_directory / "application/generated_adapter/adapter.py").read_text(encoding="utf-8")
        self.assertIn("run_supervised", source)
        self.assertIn("interpret_execution", source)
        self.assertNotIn("process.communicate", source)

    def test_customer_receipts_are_sanitized(self) -> None:
        package = self.result.package_directory
        summary = read_json(package / "verification/autonomous_probe_summary.json")
        diagnostic = read_json(package / "verification/diagnostic_summary.json")
        self.assertEqual(summary["status"], "PASS")
        self.assertNotIn("results", summary)
        self.assertNotIn("identity", diagnostic)
        with zipfile.ZipFile(self.result.package_zip) as handle:
            combined = "\n".join(handle.read(name).decode("utf-8", errors="ignore") for name in handle.namelist() if not name.endswith("/"))
        for forbidden in (str(self.temp_root), "candidate_evaluations", "raw target failures", "PROJECT_TRUTH.md"):
            self.assertNotIn(forbidden, combined)

    def test_internal_diagnostic_and_benchmark_are_retained(self) -> None:
        diagnostic = Path(self.evidence["diagnostic_bundle"])
        benchmark = self.factory / "30_BENCHMARKS/results" / f"{self.result.job_id}-pass07.json"
        self.assertTrue(diagnostic.is_file())
        self.assertTrue(benchmark.is_file())
        self.assertEqual(read_json(diagnostic)["autonomous_probes"]["status"], "PASS")
        self.assertGreater(read_json(benchmark)["package_file_count"], 20)

    def test_component_registry_has_input_and_output_contracts(self) -> None:
        registry = component_registry()
        self.assertIn("repeatable_path", registry["input_components"])
        self.assertIn("traceback_viewer", registry["output_renderers"])
        self.assertIn("execution_history", registry["layout_capabilities"])

    def test_operational_package_is_byte_reproducible(self) -> None:
        second = OperationalProjectSynthesisPipeline(self.temp_root / "factory-two").run(
            FILEFORGE,
            self.temp_root / "output-two",
            allow_help_probe=True,
            allow_autonomous_probe=True,
            require_autonomous_target_success=True,
        )
        self.assertEqual(sha256_file(self.result.package_zip), sha256_file(second.package_zip))
        self.assertEqual(self.result.package_zip.read_bytes(), second.package_zip.read_bytes())

    def test_cli_exposes_autonomous_probe_flags(self) -> None:
        completed = subprocess.run(
            [sys.executable, "-m", "adaptive_interface_synthesis", "synthesize-project", "--help"],
            cwd=ROOT,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": "src"},
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("--auto-probe", completed.stdout)
        self.assertIn("--require-autonomous-success", completed.stdout)

    def test_probe_runner_can_be_replayed_against_customer_package(self) -> None:
        report = execute_autonomous_probes(self.result.package_directory, require_target_success=True)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["summary"]["failed"], 0)


if __name__ == "__main__":
    unittest.main()
