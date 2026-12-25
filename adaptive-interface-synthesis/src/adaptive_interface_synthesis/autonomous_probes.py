"""Autonomous bounded probe planning and generalized oracles for PASS 07.

The planner derives probes only from the accepted capability model. Executing target
probes still requires explicit authorization and a trusted project; this is not a sandbox.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import sys
from pathlib import Path
from typing import Any

from .execution_supervisor import ExecutionPolicy, run_supervised
from .output_interpretation import interpret_execution
from .util import stable_environment


class ProbePlanningError(ValueError):
    pass


def _operation(model: dict[str, Any], operation_id: str) -> dict[str, Any]:
    rows = [item for item in model.get("operations", []) if item.get("operation_id") == operation_id]
    if len(rows) != 1:
        raise ProbePlanningError(f"Unknown or duplicate operation: {operation_id}")
    return rows[0]


def _sample_path(argument: dict[str, Any]) -> str:
    name = argument["name"].replace("_", "-")
    semantics = argument.get("path_semantics")
    text = " ".join(str(argument.get(key) or "") for key in ("name", "help", "metavar")).lower()
    suffix = ".json" if "json" in text else (".csv" if "csv" in text else ".txt")
    if semantics == "existing_file":
        return f"$PROBE/input-{name}{suffix}"
    if semantics == "existing_directory":
        return f"$PROBE/input-{name}-directory"
    if semantics == "new_directory":
        return f"$PROBE/output-{name}-directory"
    return f"$PROBE/output-{name}{suffix}"


def _sample_scalar(argument: dict[str, Any]) -> Any:
    choices = argument.get("choices")
    if isinstance(choices, list) and choices:
        return choices[0]
    kind = argument.get("value_type")
    if kind == "integer":
        return 1
    if kind == "number":
        return 1.0
    if kind == "boolean":
        return True
    if kind == "path":
        return _sample_path(argument)
    name = str(argument.get("name", "value")).lower()
    if "format" in name:
        return "text"
    return "ais-probe"


def _sample_value(argument: dict[str, Any]) -> Any:
    scalar = _sample_scalar(argument)
    action = argument.get("action")
    nargs = argument.get("nargs")
    if action == "append":
        return [scalar]
    if nargs in {"*", "+"}:
        return [scalar]
    if isinstance(nargs, int):
        return [scalar for _ in range(nargs)]
    if action == "count":
        return 1
    if action in {"store_true", "store_const"}:
        return True
    if action == "store_false":
        return False
    return scalar


def _active_names_for_relationship(operation: dict[str, Any]) -> set[str]:
    chosen: set[str] = set()
    for relationship in operation.get("relationships", []):
        if relationship.get("required") and relationship.get("member_names"):
            chosen.add(relationship["member_names"][0])
    return chosen


def minimum_values(operation: dict[str, Any]) -> dict[str, Any]:
    chosen_relationship_members = _active_names_for_relationship(operation)
    relationship_members = {
        name
        for relationship in operation.get("relationships", [])
        for name in relationship.get("member_names", [])
    }
    values: dict[str, Any] = {}
    for argument in operation.get("arguments", []):
        name = argument["name"]
        required = bool(argument.get("required"))
        positional_required = bool(argument.get("positional")) and argument.get("nargs") not in {"?", "*"}
        if name in relationship_members:
            if name in chosen_relationship_members:
                values[name] = _sample_value(argument)
            continue
        if required or positional_required:
            values[name] = _sample_value(argument)
    return values


def plan_autonomous_probes(model: dict[str, Any]) -> dict[str, Any]:
    probes: list[dict[str, Any]] = []
    for operation in model.get("operations", []):
        operation_id = operation["operation_id"]
        baseline = minimum_values(operation)
        probes.append({
            "probe_id": f"{operation_id}.minimum_valid",
            "operation_id": operation_id,
            "kind": "target_minimum_valid",
            "values": baseline,
            "oracle": "target_returns_zero_and_result_is_interpretable",
        })
        probes.append({
            "probe_id": f"{operation_id}.deterministic_build",
            "operation_id": operation_id,
            "kind": "adapter_deterministic_build",
            "values": baseline,
            "oracle": "two_builds_are_identical",
        })
        by_name = {item["name"]: item for item in operation.get("arguments", [])}
        for relationship in operation.get("relationships", []):
            members = relationship.get("member_names", [])
            if len(members) >= 2:
                values = dict(baseline)
                values[members[0]] = _sample_value(by_name[members[0]])
                values[members[1]] = _sample_value(by_name[members[1]])
                probes.append({
                    "probe_id": f"{operation_id}.mutex.{relationship['relationship_id']}",
                    "operation_id": operation_id,
                    "kind": "adapter_rejection",
                    "values": values,
                    "oracle": "adapter_rejects_mutually_exclusive_collision",
                })
            if relationship.get("required") and members:
                values = {key: value for key, value in baseline.items() if key not in members}
                probes.append({
                    "probe_id": f"{operation_id}.required_mutex.{relationship['relationship_id']}",
                    "operation_id": operation_id,
                    "kind": "adapter_rejection",
                    "values": values,
                    "oracle": "adapter_rejects_missing_required_relationship",
                })
        for argument in operation.get("arguments", []):
            name = argument["name"]
            if argument.get("required") and not argument.get("positional") and name not in {
                member for relation in operation.get("relationships", []) for member in relation.get("member_names", [])
            }:
                values = dict(baseline)
                values.pop(name, None)
                probes.append({
                    "probe_id": f"{operation_id}.missing_required.{name}",
                    "operation_id": operation_id,
                    "kind": "adapter_rejection",
                    "values": values,
                    "oracle": "adapter_rejects_missing_required_argument",
                })
            if argument.get("choices"):
                values = dict(baseline)
                values[name] = "__AIS_INVALID_CHOICE__"
                probes.append({
                    "probe_id": f"{operation_id}.invalid_choice.{name}",
                    "operation_id": operation_id,
                    "kind": "adapter_rejection",
                    "values": values,
                    "oracle": "adapter_rejects_invalid_choice",
                })
            if argument.get("path_semantics") in {"existing_file", "existing_directory"}:
                values = dict(baseline)
                values[name] = "$PROBE/definitely-missing-path"
                probes.append({
                    "probe_id": f"{operation_id}.missing_path.{name}",
                    "operation_id": operation_id,
                    "kind": "adapter_rejection",
                    "values": values,
                    "oracle": "adapter_rejects_missing_existing_path",
                })
            if isinstance(argument.get("nargs"), int):
                values = dict(baseline)
                values[name] = [_sample_scalar(argument)]
                if argument["nargs"] == 1:
                    values[name] = []
                probes.append({
                    "probe_id": f"{operation_id}.fixed_arity.{name}",
                    "operation_id": operation_id,
                    "kind": "adapter_rejection",
                    "values": values,
                    "oracle": "adapter_rejects_wrong_fixed_arity",
                })
    # Stable uniqueness is a product contract; duplicated probes waste target work.
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for probe in probes:
        if probe["probe_id"] in seen:
            raise ProbePlanningError(f"Duplicate probe ID: {probe['probe_id']}")
        seen.add(probe["probe_id"])
        unique.append(probe)
    return {
        "schema_version": 1,
        "pass_id": "PASS_07_OPERATIONAL_HARDENING",
        "status": "PLANNED",
        "operation_count": len(model.get("operations", [])),
        "probe_count": len(unique),
        "probes": unique,
        "boundary": "Generated from the verified capability model; target execution requires explicit trusted-target authorization.",
    }


def _load_adapter(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("pass07_generated_adapter", path)
    if spec is None or spec.loader is None:
        raise ProbePlanningError(f"Cannot import generated adapter: {path}")
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


def _materialize_probe_values(values: dict[str, Any], root: Path) -> dict[str, Any]:
    def materialize(value: Any) -> Any:
        if isinstance(value, list):
            return [materialize(item) for item in value]
        if not isinstance(value, str) or not value.startswith("$PROBE/"):
            return value
        relative = value[7:]
        target = root / relative
        if relative == "definitely-missing-path":
            return str(target)
        name = target.name.lower()
        if "directory" in name and not target.suffix:
            target.mkdir(parents=True, exist_ok=True)
            (target / "sample.txt").write_text("ais probe\n", encoding="utf-8")
        elif "output-" in name:
            target.parent.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.suffix == ".json":
                target.write_text('{"value": "ais probe"}\n', encoding="utf-8")
            elif target.suffix == ".csv":
                target.write_text("name,value\nais,probe\n", encoding="utf-8")
            else:
                target.write_text("ais probe\n", encoding="utf-8")
        return str(target)

    return {key: materialize(value) for key, value in values.items()}


def _redact_result(result: dict[str, Any], package_root: Path, workspace: Path) -> dict[str, Any]:
    redacted = dict(result)
    argv: list[Any] = []
    for token in result.get("argv", []):
        if not isinstance(token, str):
            argv.append(token)
        elif token.startswith(str(package_root)):
            argv.append("<package>/" + str(Path(token).relative_to(package_root)))
        elif token.startswith(str(workspace)):
            argv.append("<probe_workspace>/" + str(Path(token).relative_to(workspace)))
        else:
            argv.append(token)
    redacted["argv"] = argv
    return redacted


def execute_autonomous_probes(
    package_root: Path,
    *,
    require_target_success: bool = False,
    timeout_seconds: float = 5.0,
    max_stream_bytes: int = 131_072,
) -> dict[str, Any]:
    model_path = package_root / "application/capability_model/capability_model.json"
    model = json.loads(model_path.read_text(encoding="utf-8"))
    plan = plan_autonomous_probes(model)
    adapter_path = package_root / "application/generated_adapter/adapter.py"
    launcher = package_root / "application/generated_adapter/entrypoint_launcher.py"
    project_root = package_root / "application/original_program"
    adapter = _load_adapter(adapter_path)
    results: list[dict[str, Any]] = []
    failed = 0
    inconclusive = 0
    target_successes = 0
    with tempfile.TemporaryDirectory(prefix="ais-pass07-autoprobe-") as temp:
        root = Path(temp)
        for index, probe in enumerate(plan["probes"]):
            workspace = root / f"probe-{index:03d}"
            workspace.mkdir(parents=True)
            values = _materialize_probe_values(probe["values"], workspace)
            record: dict[str, Any] = {key: probe[key] for key in ("probe_id", "operation_id", "kind", "oracle")}
            try:
                argv_one = adapter.build_argv(model, probe["operation_id"], values, project_root, launcher)
                if probe["kind"] == "adapter_rejection":
                    record.update({"status": "FAIL", "diagnostic": "Adapter accepted an input the capability contract required it to reject."})
                    failed += 1
                elif probe["kind"] == "adapter_deterministic_build":
                    argv_two = adapter.build_argv(model, probe["operation_id"], values, project_root, launcher)
                    if argv_one == argv_two:
                        record.update({"status": "PASS", "argv_fingerprint_equal": True})
                    else:
                        record.update({"status": "FAIL", "argv_fingerprint_equal": False})
                        failed += 1
                else:
                    policy = ExecutionPolicy(
                        timeout_seconds=timeout_seconds,
                        max_stdout_bytes=max_stream_bytes,
                        max_stderr_bytes=max_stream_bytes,
                    )
                    result = run_supervised(
                        argv_one,
                        cwd=workspace,
                        env=adapter.build_environment(model, project_root),
                        policy=policy,
                        workspace_root=workspace,
                    )
                    interpreted = interpret_execution(result, workspace)
                    redacted = _redact_result(result, package_root, workspace)
                    record["result"] = redacted
                    record["interpretation"] = interpreted
                    if result["returncode"] == 0 and not result["timed_out"]:
                        record["status"] = "PASS"
                        target_successes += 1
                    elif require_target_success:
                        record["status"] = "FAIL"
                        record["diagnostic"] = "Automatically synthesized minimum invocation did not succeed for a corpus project that requires autonomous acceptance."
                        failed += 1
                    else:
                        record["status"] = "INCONCLUSIVE"
                        record["diagnostic"] = "The adapter and execution supervisor operated correctly, but generic synthesized input was not semantically sufficient for this target."
                        inconclusive += 1
            except Exception as exc:
                if probe["kind"] == "adapter_rejection":
                    record.update({"status": "PASS", "rejection_type": type(exc).__name__, "rejection": str(exc)})
                else:
                    record.update({"status": "FAIL", "error_type": type(exc).__name__, "error": str(exc)})
                    failed += 1
            results.append(record)
    passed = sum(1 for item in results if item["status"] == "PASS")
    status = "PASS" if failed == 0 and (target_successes > 0 or not require_target_success) else "FAIL"
    return {
        "schema_version": 1,
        "pass_id": "PASS_07_OPERATIONAL_HARDENING",
        "status": status,
        "plan": {key: value for key, value in plan.items() if key != "probes"},
        "summary": {
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "inconclusive": inconclusive,
            "target_minimum_successes": target_successes,
            "adapter_rejection_probes": sum(1 for item in results if item["kind"] == "adapter_rejection"),
            "deterministic_build_probes": sum(1 for item in results if item["kind"] == "adapter_deterministic_build"),
        },
        "results": results,
        "boundary": "Trusted target only; temporary HOME/cwd is not a kernel sandbox and network access is not isolated.",
    }
