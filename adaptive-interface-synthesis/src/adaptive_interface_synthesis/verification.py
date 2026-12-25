"""Controlled evidence collection and generated-package verification."""

from __future__ import annotations

import json
import py_compile
import sys
import tempfile
from pathlib import Path
from typing import Any

from .capability import REPRODUCIBLE_TIMESTAMP
from .errors import VerificationError
from .gui_contract import validate_gui_contract
from .models import ParserSpec
from .util import base_python_executable, stable_environment, utc_now
from .package_integrity import package_checksums
from .execution_supervisor import ExecutionPolicy, run_supervised
from .package_integrity import remove_python_caches


def public_help_summary(help_probe: dict[str, Any] | None) -> dict[str, Any]:
    if not help_probe:
        return {"status": "NOT_RUN"}
    return {
        "schema_version": help_probe.get("schema_version", 1),
        "probe": help_probe.get("probe"),
        "status": help_probe.get("status"),
        "command": help_probe.get("command"),
        "shell": help_probe.get("shell"),
        "timeout_seconds": help_probe.get("timeout_seconds"),
        "returncode": help_probe.get("returncode"),
        "expected_tokens": help_probe.get("expected_tokens", []),
        "missing_argument_tokens": help_probe.get("missing_argument_tokens", []),
        "safety_boundary": help_probe.get("safety_boundary"),
    }


def probe_help(source: Path, parser: ParserSpec, *, timeout_seconds: float = 5.0) -> dict[str, Any]:
    """Run only --help for an explicitly trusted target and cross-check discovered tokens."""
    with tempfile.TemporaryDirectory(prefix="ais-help-probe-") as temp:
        temp_path = Path(temp)
        env = stable_environment()
        env["HOME"] = str(temp_path / "home")
        env["TMPDIR"] = str(temp_path / "tmp")
        (temp_path / "home").mkdir()
        (temp_path / "tmp").mkdir()
        completed = run_supervised(
            [base_python_executable(), str(source), "--help"],
            cwd=temp_path,
            env=env,
            policy=ExecutionPolicy(timeout_seconds=timeout_seconds, max_stdout_bytes=2_097_152, max_stderr_bytes=2_097_152),
            workspace_root=temp_path,
        )
        if completed["timed_out"]:
            raise VerificationError("Controlled --help probe timed out.", details={"timeout_seconds": timeout_seconds})
    combined = completed["stdout"] + "\n" + completed["stderr"]
    expected_tokens: list[str] = []
    missing_tokens: list[str] = []
    for argument in parser.arguments:
        tokens = argument.flags if not argument.positional else [argument.metavar or argument.name]
        expected_tokens.extend(tokens)
        if not any(token in combined for token in tokens):
            missing_tokens.append(argument.name)
    status = "PASS" if completed["returncode"] == 0 and not missing_tokens else "FAIL"
    report = {
        "schema_version": 2,
        "probe": "python_script_help",
        "status": status,
        "executed_at_utc": utc_now(),
        "command": ["<python>", source.name, "--help"],
        "shell": False,
        "timeout_seconds": timeout_seconds,
        "returncode": completed["returncode"],
        "stdout": completed["stdout"],
        "stderr": completed["stderr"],
        "expected_tokens": expected_tokens,
        "missing_argument_tokens": missing_tokens,
        "safety_boundary": "trusted_input_only; temporary cwd/home; proxies removed; no kernel-level network or filesystem sandbox",
    }
    if status != "PASS":
        raise VerificationError("Static argparse discovery did not agree with the controlled --help surface.", details=report)
    return report


def _redact_adapter_result(parsed: dict[str, Any], program_name: str) -> dict[str, Any]:
    result = dict(parsed)
    if "duration_seconds" in result:
        result["duration_seconds"] = "observed_not_retained_in_reproducible_package"
    if isinstance(result.get("argv"), list):
        redacted_argv = list(result["argv"])
        if redacted_argv:
            redacted_argv[0] = "<python>"
        if len(redacted_argv) > 1:
            redacted_argv[1] = f"application/original_program/{program_name}"
        result["argv"] = redacted_argv
    return result


def verify_generated_package(
    package_root: Path,
    *,
    values: dict[str, Any] | None = None,
    expected_stdout: str | None = None,
) -> dict[str, Any]:
    remove_python_caches(package_root)
    py_files = sorted(package_root.rglob("*.py"))
    compile_failures: list[str] = []
    with tempfile.TemporaryDirectory(prefix="ais-compile-") as compile_temp:
        compile_root = Path(compile_temp)
        for index, path in enumerate(py_files):
            try:
                py_compile.compile(str(path), cfile=str(compile_root / f"{index}.pyc"), doraise=True)
            except py_compile.PyCompileError as exc:
                compile_failures.append(str(exc))

    forbidden_names = {
        "START_HERE.md", "BREADCRUMB.md", "HANDOFF.md", "PROJECT_TRUTH.md", "russian_doll_config.json",
        "PROPAGATION_MANIFEST.md", "TODO_FINISH_ME.md", "EVIDENCE_LOG.md",
    }
    forbidden_hits = [str(path.relative_to(package_root)) for path in package_root.rglob("*") if path.name in forbidden_names]
    pycache_hits = [str(path.relative_to(package_root)) for path in package_root.rglob("__pycache__")]
    pyc_hits = [str(path.relative_to(package_root)) for path in package_root.rglob("*.pyc")]

    model_path = package_root / "application" / "capability_model" / "capability_model.json"
    gui_contract_path = package_root / "application" / "adaptive_gui_runtime" / "gui_contract.json"
    try:
        model = json.loads(model_path.read_text(encoding="utf-8"))
        gui_contract = json.loads(gui_contract_path.read_text(encoding="utf-8"))
        gui_validation = validate_gui_contract(gui_contract, model)
    except (OSError, json.JSONDecodeError) as exc:
        raise VerificationError("Generated GUI/model contracts are unreadable.", details={"error": str(exc)}) from exc

    adapter_result: dict[str, Any] | None = None
    if values is not None:
        adapter = package_root / "application" / "generated_adapter" / "adapter.py"
        program_dir = package_root / "application" / "original_program"
        program_files = sorted(program_dir.glob("*.py"))
        if len(program_files) != 1:
            raise VerificationError("Generated package must contain exactly one Python source program.")
        with tempfile.TemporaryDirectory(prefix="ais-values-") as values_temp:
            values_path = Path(values_temp) / "verification_values.json"
            values_path.write_text(json.dumps(values, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            completed = run_supervised(
                [
                    base_python_executable(), str(adapter), "--model", str(model_path), "--program", str(program_files[0]),
                    "--values-json", str(values_path), "--timeout", "10",
                ],
                cwd=package_root,
                env=stable_environment(),
                policy=ExecutionPolicy(timeout_seconds=15, max_stdout_bytes=8_388_608, max_stderr_bytes=8_388_608),
                workspace_root=package_root,
            )
        try:
            raw_parsed = json.loads(completed["stdout"])
        except json.JSONDecodeError:
            raw_parsed = {"raw_stdout": completed["stdout"]}
        parsed = _redact_adapter_result(raw_parsed, program_files[0].name) if isinstance(raw_parsed, dict) else {"result": raw_parsed}
        adapter_result = {
            "launcher_returncode": completed["returncode"],
            "result": parsed,
            "launcher_stderr": completed["stderr"],
        }
        if completed["returncode"] != 0:
            raise VerificationError("Generated adapter verification failed.", details=adapter_result)
        if expected_stdout is not None and expected_stdout not in str(parsed.get("stdout", "")):
            raise VerificationError(
                "Generated adapter stdout did not contain the expected verification text.",
                details={"expected_stdout": expected_stdout, "adapter_result": adapter_result},
            )

    status = "PASS" if not compile_failures and not forbidden_hits and not pycache_hits and not pyc_hits else "FAIL"
    report = {
        "schema_version": 2,
        "status": status,
        "verified_at_utc": REPRODUCIBLE_TIMESTAMP,
        "timestamp_policy": "fixed_reproducible_package_timestamp_not_wall_clock",
        "python_files_compiled": len(py_files),
        "compile_failures": compile_failures,
        "forbidden_internal_artifacts": forbidden_hits,
        "build_cache_artifacts": pycache_hits + pyc_hits,
        "gui_contract_validation": gui_validation,
        "adapter_execution": adapter_result or {"status": "NOT_RUN"},
        "visual_gui_verification": "NOT_PERFORMED",
    }
    if status != "PASS":
        raise VerificationError("Generated-package verification failed.", details=report)
    return report


