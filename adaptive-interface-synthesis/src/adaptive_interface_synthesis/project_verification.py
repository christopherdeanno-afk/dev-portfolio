"""PASS 06 runtime-help reconciliation and generated-project wrapper verification."""

from __future__ import annotations

import json
import py_compile
import sys
import tempfile
from pathlib import Path
from typing import Any

from .errors import VerificationError
from .project_discovery import ProjectParserSpec
from .project_templates import ENTRYPOINT_LAUNCHER_SOURCE
from .project_validation import validate_project_model
from .util import base_python_executable, stable_environment
from .execution_supervisor import ExecutionPolicy, run_supervised


def _environment(identity: dict[str, Any], project_root: Path, home: Path) -> dict[str, str]:
    env = stable_environment()
    env["HOME"] = str(home)
    env["TMPDIR"] = str(home / "tmp")
    (home / "tmp").mkdir(parents=True, exist_ok=True)
    source_root = str((project_root / identity["launch"]["pythonpath_root"]).resolve())
    env["PYTHONPATH"] = source_root
    return env


def _runtime_python(identity: dict[str, Any]) -> str:
    dependency = identity.get("dependency_contract", {})
    distribution = identity.get("distribution", {})
    if dependency.get("mode") == "host_environment_required" or distribution.get("layout") == "wheel_distribution":
        return sys.executable
    return base_python_executable()


def _runtime_python_for_model(model: dict[str, Any]) -> str:
    program = model.get("program", {}) if isinstance(model, dict) else {}
    dependency = program.get("dependency_contract", {}) if isinstance(program, dict) else {}
    distribution = program.get("distribution", {}) if isinstance(program, dict) else {}
    if dependency.get("mode") == "host_environment_required" or distribution.get("layout") == "wheel_distribution":
        return sys.executable
    return base_python_executable()


def _launch_prefix(identity: dict[str, Any], project_root: Path, launcher: Path) -> list[str]:
    launch = identity["launch"]
    runtime_python = _runtime_python(identity)
    if launch["kind"] == "console_script_callable":
        return [
            runtime_python, str(launcher), "--project-root", str(project_root),
            "--pythonpath-root", launch["pythonpath_root"], "--module", launch["module"],
            "--callable", launch["callable"], "--display-command", launch["display_command"], "--",
        ]
    return [runtime_python, "-m", launch["module"]]


def probe_project_help(project_root: Path, identity: dict[str, Any], spec: ProjectParserSpec, *, timeout_seconds: float = 8.0) -> dict[str, Any]:
    """Execute only root/subcommand --help after explicit trusted-target authorization."""
    operation_reports: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="ais-pass06-help-") as temp:
        temp_root = Path(temp)
        launcher = temp_root / "entrypoint_launcher.py"
        launcher.write_text(ENTRYPOINT_LAUNCHER_SOURCE, encoding="utf-8")
        env = _environment(identity, project_root, temp_root / "home")
        prefix = _launch_prefix(identity, project_root, launcher)
        root = run_supervised(
            prefix + ["--help"], cwd=temp_root, env=env,
            policy=ExecutionPolicy(timeout_seconds=timeout_seconds, max_stdout_bytes=2_097_152, max_stderr_bytes=2_097_152),
            workspace_root=temp_root,
        )
        combined_root = root["stdout"] + "\n" + root["stderr"]
        missing_operations = [operation.operation_id for operation in spec.operations if operation.command_path and not any(token in combined_root for token in operation.command_path)]
        if root["returncode"] != 0 or missing_operations:
            raise VerificationError("Project root help did not match static discovery.", details={"returncode": root["returncode"], "missing_operations": missing_operations, "stdout": root["stdout"], "stderr": root["stderr"]})
        for operation in spec.operations:
            command = prefix + list(operation.command_path) + ["--help"]
            completed = run_supervised(
                command, cwd=temp_root, env=env,
                policy=ExecutionPolicy(timeout_seconds=timeout_seconds, max_stdout_bytes=2_097_152, max_stderr_bytes=2_097_152),
                workspace_root=temp_root,
            )
            combined = completed["stdout"] + "\n" + completed["stderr"]
            missing: list[str] = []
            expected: list[str] = []
            for argument in operation.parser.arguments:
                tokens = argument.flags if not argument.positional else [argument.metavar or argument.name]
                expected.extend(tokens)
                if not any(token in combined for token in tokens):
                    missing.append(argument.name)
            report = {
                "operation_id": operation.operation_id,
                "command": [identity["launch"]["display_command"], *operation.command_path, "--help"],
                "returncode": completed["returncode"],
                "expected_tokens": expected,
                "missing_argument_tokens": missing,
                "stdout": completed["stdout"],
                "stderr": completed["stderr"],
            }
            operation_reports.append(report)
            if completed["returncode"] != 0 or missing:
                raise VerificationError("Project operation help did not match static discovery.", details=report)
    return {
        "schema_version": 1,
        "status": "PASS",
        "probe": "trusted_project_root_and_operation_help",
        "root_command": [identity["launch"]["display_command"], "--help"],
        "root_returncode": root["returncode"],
        "operation_count": len(operation_reports),
        "operations": operation_reports,
        "shell": False,
        "timeout_seconds": timeout_seconds,
        "safety_boundary": "trusted target only; temporary cwd/home; no kernel filesystem or network sandbox",
    }


def verify_project_package(package_root: Path, verification_cases: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="ais-pass06-compile-") as temp:
        for index, path in enumerate(sorted(package_root.rglob("*.py"))):
            try:
                py_compile.compile(str(path), cfile=str(Path(temp) / f"{index}.pyc"), doraise=True)
            except py_compile.PyCompileError as exc:
                failures.append(str(exc))
    model_path = package_root / "application/capability_model/capability_model.json"
    try:
        model = json.loads(model_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise VerificationError(f"PASS 06 package model is unreadable: {exc}") from exc
    model_validation = validate_project_model(model)
    results: list[dict[str, Any]] = []
    if verification_cases:
        adapter = package_root / "application/generated_adapter/adapter.py"
        project_root = package_root / "application/original_program"
        launcher = package_root / "application/generated_adapter/entrypoint_launcher.py"
        runtime_python = _runtime_python_for_model(model)
        for index, case in enumerate(verification_cases):
            operation_id = str(case.get("operation_id", ""))
            values = case.get("values")
            if not isinstance(values, dict):
                raise VerificationError("PASS 06 verification case values must be an object.", details={"index": index})
            with tempfile.TemporaryDirectory(prefix=f"ais-pass06-case-{index}-") as temp:
                temp_root = Path(temp)
                values_path = temp_root / "values.json"
                values_path.write_text(json.dumps(values, sort_keys=True), encoding="utf-8")
                workspace = temp_root / "workspace"
                workspace.mkdir()
                # Materialize optional input fixtures inside the isolated workspace.
                for relative, content in dict(case.get("workspace_files", {})).items():
                    target = workspace / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(str(content), encoding="utf-8")
                resolved_values = {
                    key: (str(workspace / value[11:]) if isinstance(value, str) and value.startswith("$WORKSPACE/") else value)
                    for key, value in values.items()
                }
                values_path.write_text(json.dumps(resolved_values, sort_keys=True), encoding="utf-8")
                completed = run_supervised([
                    runtime_python, str(adapter), "--model", str(model_path), "--project-root", str(project_root),
                    "--entrypoint-launcher", str(launcher), "--operation", operation_id, "--values-json", str(values_path),
                    "--working-directory", str(workspace), "--timeout", str(case.get("timeout", 10)),
                ], cwd=package_root, env=stable_environment(),
                    policy=ExecutionPolicy(timeout_seconds=float(case.get("timeout", 10)) + 8, max_stdout_bytes=8_388_608, max_stderr_bytes=8_388_608),
                    workspace_root=workspace)
                try:
                    parsed = json.loads(completed["stdout"])
                except json.JSONDecodeError:
                    parsed = {"raw_stdout": completed["stdout"]}
                if isinstance(parsed, dict):
                    # Wall-clock duration is useful internally but cannot enter the deterministic customer receipt.
                    if "duration_seconds" in parsed:
                        parsed["duration_seconds"] = "observed_not_retained_in_reproducible_package"
                if isinstance(parsed, dict) and isinstance(parsed.get("argv"), list):
                    redacted_argv: list[Any] = []
                    for token in parsed["argv"]:
                        if not isinstance(token, str):
                            redacted_argv.append(token)
                            continue
                        if token == runtime_python:
                            redacted_argv.append("<python>")
                        elif token.startswith(str(package_root)):
                            redacted_argv.append("<package>/" + str(Path(token).relative_to(package_root)))
                        elif token.startswith(str(workspace)):
                            redacted_argv.append("<runtime_workspace>/" + str(Path(token).relative_to(workspace)))
                        else:
                            redacted_argv.append(token)
                    parsed["argv"] = redacted_argv
                result = {"operation_id": operation_id, "launcher_returncode": completed["returncode"], "result": parsed, "launcher_stderr": completed["stderr"]}
                results.append(result)
                expected_returncode = int(case.get("expected_returncode", 0))
                if completed["returncode"] != expected_returncode:
                    raise VerificationError("PASS 06 adapter execution returned an unexpected code.", details={"case": case, "result": result})
                expected_stdout = case.get("expected_stdout")
                if expected_stdout is not None and expected_stdout not in str(parsed.get("stdout", "")):
                    raise VerificationError("PASS 06 adapter stdout mismatch.", details={"expected": expected_stdout, "result": result})
                expected_created = set(case.get("expected_created", []))
                observed_created = set(parsed.get("workspace_changes", {}).get("created", []))
                if not expected_created.issubset(observed_created):
                    raise VerificationError("PASS 06 generated-file detection mismatch.", details={"expected_created": sorted(expected_created), "observed_created": sorted(observed_created)})
    cache_hits = [str(path.relative_to(package_root)) for path in package_root.rglob("__pycache__")] + [str(path.relative_to(package_root)) for path in package_root.rglob("*.pyc")]
    forbidden = [str(path.relative_to(package_root)) for path in package_root.rglob("*") if path.name in {"PROJECT_TRUTH.md", "START_HERE.md", "russian_doll_config.json", "HANDOFF.md"}]
    if failures or cache_hits or forbidden:
        raise VerificationError("PASS 06 generated-project package verification failed.", details={"compile_failures": failures, "cache_hits": cache_hits, "forbidden": forbidden})
    return {
        "schema_version": 1,
        "status": "PASS",
        "python_files_compiled": len(list(package_root.rglob("*.py"))),
        "model_validation": model_validation,
        "execution_cases": results,
        "visual_gui_verification": "NOT_PERFORMED",
        "sandboxing": "NOT_IMPLEMENTED",
    }
