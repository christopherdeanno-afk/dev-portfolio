"""Independent behavioral verification and holdout execution for PASS 11."""
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any, Iterable

from adaptive_interface_synthesis.execution_supervisor import ExecutionPolicy, run_supervised
from adaptive_interface_synthesis.project_identification import identify_project
from adaptive_interface_synthesis.project_templates import ENTRYPOINT_LAUNCHER_SOURCE
from adaptive_interface_synthesis.project_verification import _environment, _launch_prefix
from adaptive_interface_synthesis.util import sha256_bytes


def run_behavioral_cases(
    source_root: Path,
    report: dict[str, Any],
    cases: Iterable[dict[str, Any]],
    *,
    entry_point: str | None = None,
    timeout_seconds: float = 8.0,
) -> dict[str, Any]:
    source_root = source_root.resolve()
    identity = identify_project(source_root, entry_point=entry_point)
    operations = {item["operation_id"]: item for item in report.get("operations", [])}
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="ais-pass11-behavioral-verify-") as temp:
        root = Path(temp)
        launcher = root / "entrypoint_launcher.py"
        launcher.write_text(ENTRYPOINT_LAUNCHER_SOURCE, encoding="utf-8")
        env = _environment(identity, source_root, root / "home")
        prefix = _launch_prefix(identity, source_root, launcher)
        for index, case in enumerate(cases, start=1):
            operation_id = str(case["operation_id"])
            operation = operations.get(operation_id)
            if operation is None:
                raise ValueError(f"Unknown behavioral operation: {operation_id}")
            raw_suffix = [str(item) for item in case.get("argv_suffix", [])]
            suffix: list[str] = []
            display_suffix: list[str] = []
            for item in raw_suffix:
                if item == "<fixture:svg>":
                    target = root / f"case-{index:03d}-input.svg"
                    target.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"><rect width="2" height="2" fill="black"/></svg>\n', encoding="utf-8")
                    suffix.append(str(target)); display_suffix.append(item)
                elif item == "<fixture:json5>":
                    target = root / f"case-{index:03d}-input.json5"
                    target.write_text('{answer: 42}\n', encoding="utf-8")
                    suffix.append(str(target)); display_suffix.append(item)
                elif item.startswith("<output:") and item.endswith(">"):
                    extension = item[len("<output:"):-1]
                    target = root / f"case-{index:03d}-output.{extension}"
                    suffix.append(str(target)); display_suffix.append(item)
                else:
                    suffix.append(item); display_suffix.append(item)
            argv = prefix + [*operation.get("command_path", []), *suffix]
            result = run_supervised(
                argv,
                cwd=root,
                env=env,
                policy=ExecutionPolicy(timeout_seconds=timeout_seconds),
                workspace_root=root,
            )
            expected = case.get("expected_returncode")
            if expected == "nonzero":
                passed = result["returncode"] != 0
            else:
                passed = result["returncode"] == int(expected)
            expected_stdout = case.get("expected_stdout")
            if expected_stdout is not None:
                passed = passed and result["stdout"].strip() == str(expected_stdout).strip()
            expected_stderr_token = case.get("expected_stderr_token")
            if expected_stderr_token is not None:
                passed = passed and str(expected_stderr_token) in result["stderr"]
            expected_created_min = case.get("expected_created_min")
            if expected_created_min is not None:
                passed = passed and len(result["workspace_changes"].get("created", [])) >= int(expected_created_min)
            results.append({
                "case_id": str(case.get("case_id") or f"case-{index:03d}"),
                "kind": str(case.get("kind") or "holdout"),
                "operation_id": operation_id,
                "argv_suffix": display_suffix,
                "expected_returncode": expected,
                "returncode": result["returncode"],
                "stdout_sha256": sha256_bytes(result["stdout"].encode("utf-8")),
                "stderr_sha256": sha256_bytes(result["stderr"].encode("utf-8")),
                "workspace_changes": result["workspace_changes"],
                "timed_out": result["timed_out"],
                "status": "PASS" if passed else "FAIL",
            })
    return {
        "schema_version": 1,
        "status": "PASS" if all(item["status"] == "PASS" for item in results) else "FAIL",
        "case_count": len(results),
        "pass_count": sum(item["status"] == "PASS" for item in results),
        "failure_count": sum(item["status"] != "PASS" for item in results),
        "cases": results,
        "shared_supervisor": True,
        "shell": False,
    }
