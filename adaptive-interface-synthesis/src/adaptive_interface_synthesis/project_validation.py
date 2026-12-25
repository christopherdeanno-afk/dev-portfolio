"""Validation for PASS 06 and PASS 07 multi-operation capability contracts."""

from __future__ import annotations

import re
from typing import Any

from .errors import VerificationError
from .contracts import CURRENT_GUI_SCHEMA, CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_VERSION

_HASH = re.compile(r"[0-9a-f]{64}")
_SUPPORTED_MODELS = {(3, "0.6.0-dev6", 2), (4, "0.7.0-dev7", 3), (5, "0.8.0-dev8", 4), (6, "0.9.0-dev9", 5), (7, "0.10.0-dev10", 6), (8, "0.11.0-dev11", 7), (CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_VERSION, CURRENT_GUI_SCHEMA)}


def validate_project_model(model: dict[str, Any]) -> dict[str, Any]:
    findings: list[str] = []
    gui = model.get("gui")
    gui_schema = gui.get("schema_version") if isinstance(gui, dict) else None
    identity = (model.get("schema_version"), model.get("model_version"), gui_schema)
    if identity not in _SUPPORTED_MODELS:
        findings.append(f"unsupported schema/model/GUI version tuple: {identity!r}")
    program = model.get("program")
    if not isinstance(program, dict):
        findings.append("program must be an object")
    else:
        if not isinstance(program.get("source_tree_sha256"), str) or not _HASH.fullmatch(program["source_tree_sha256"]):
            findings.append("program.source_tree_sha256 must be SHA-256")
        launch = program.get("launch")
        if not isinstance(launch, dict) or launch.get("kind") not in {"console_script_callable", "python_module"}:
            findings.append("program.launch kind is unsupported")
    operations = model.get("operations")
    if not isinstance(operations, list) or not operations:
        findings.append("operations must be nonempty")
    else:
        ids: set[str] = set()
        for operation in operations:
            if not isinstance(operation, dict):
                findings.append("operation must be an object"); continue
            operation_id = operation.get("operation_id")
            if not isinstance(operation_id, str) or not operation_id or operation_id in ids:
                findings.append(f"invalid or duplicate operation_id: {operation_id!r}")
            ids.add(str(operation_id))
            command_path = operation.get("command_path")
            if not isinstance(command_path, list) or not all(isinstance(item, str) and item for item in command_path):
                findings.append(f"operation {operation_id} command_path must be strings")
            arguments = operation.get("arguments")
            if not isinstance(arguments, list) or not arguments:
                findings.append(f"operation {operation_id} arguments must be nonempty"); continue
            names: set[str] = set()
            for argument in arguments:
                if not isinstance(argument, dict):
                    findings.append(f"operation {operation_id} argument must be object"); continue
                name = argument.get("name")
                if not isinstance(name, str) or not name or name in names:
                    findings.append(f"operation {operation_id} invalid duplicate argument {name!r}")
                names.add(str(name))
                if argument.get("value_type") == "path" and argument.get("path_semantics") not in {"existing_file", "new_file", "existing_directory", "new_directory"}:
                    findings.append(f"operation {operation_id} path {name} lacks bounded path semantics")
            execution = operation.get("execution")
            if not isinstance(execution, dict) or execution.get("shell") is not False:
                findings.append(f"operation {operation_id} must declare shell=false")
            elif execution.get("output_detection") != "workspace_before_after_sha256":
                findings.append(f"operation {operation_id} must declare output detection")
            if model.get("schema_version") in {4, 5, 6, 7, 8, 9} and execution.get("supervisor") != "shared_bounded_execution_supervisor":
                findings.append(f"operation {operation_id} lacks PASS 07 shared supervisor")
    if not isinstance(gui, dict):
        findings.append("GUI contract must be an object")
    else:
        gui_ops = gui.get("operations")
        if not isinstance(gui_ops, list) or [item.get("operation_id") for item in gui_ops if isinstance(item, dict)] != [item.get("operation_id") for item in operations or [] if isinstance(item, dict)]:
            findings.append("GUI operations must match model operations exactly")
    safety = model.get("safety")
    if not isinstance(safety, dict) or safety.get("static_discovery_imports_target") is not False or safety.get("generated_adapter_uses_shell") is not False:
        findings.append("static/no-shell safety assertions are missing")
    if model.get("schema_version") in {4, 5, 6, 7, 8, 9}:
        policy = model.get("runtime_policy")
        interpretation = model.get("output_interpretation")
        if not isinstance(policy, dict) or policy.get("live_streaming") is not True or not isinstance(policy.get("max_stdout_bytes"), int):
            findings.append("PASS 07 runtime policy is invalid")
        if not isinstance(interpretation, dict) or interpretation.get("executes_output_files") is not False:
            findings.append("PASS 07 output interpretation contract is invalid")
        if model.get("schema_version") in {5, 6, 7, 8}:
            dependency = program.get("dependency_contract") if isinstance(program, dict) else None
            external = model.get("external_distribution_policy")
            if not isinstance(dependency, dict) or dependency.get("bundled_by_wrapper") is not False:
                findings.append("PASS 08 dependency contract must state that dependencies are not bundled")
            if not isinstance(external, dict) or external.get("foreign_source_mutation_allowed") is not False:
                findings.append("PASS 08 external distribution policy is invalid")
        if model.get("schema_version") == CURRENT_PROJECT_MODEL_SCHEMA:
            coherence = model.get("coherence_contract")
            if not isinstance(coherence, dict):
                findings.append("PASS 09 coherence contract is missing")
            else:
                if coherence.get("canonical_execution_owner") != "execution_supervisor.run_supervised_or_ExecutionSession":
                    findings.append("PASS 09 canonical execution owner mismatch")
                if coherence.get("canonical_packaging_owner") != "package_integrity.finalize_package":
                    findings.append("PASS 09 canonical packaging owner mismatch")
                if coherence.get("preview_execution_argv_policy") != "same_adapter_build_argv_function":
                    findings.append("PASS 09 preview/execution argv policy mismatch")
            for operation in operations or []:
                if isinstance(operation, dict):
                    execution = operation.get("execution", {})
                    if execution.get("preview_argv_source") != execution.get("executed_argv_source"):
                        findings.append(f"operation {operation.get('operation_id')} preview/execution argv sources differ")
            if model.get("schema_version") == 8:
                support_source = model.get("support_source")
                if not isinstance(support_source, dict) or support_source.get("kind") not in {"STATIC_VERIFIED", "EXPERIMENTAL_BEHAVIORAL_PREVIEW", "RESTRICTED_BEHAVIORAL_SUPPORT"}:
                    findings.append("PASS 11 support-source contract is missing or invalid")
                elif support_source.get("provider_direct_promotion_authority") is not False:
                    findings.append("PASS 11 provider must not own promotion authority")
                if isinstance(support_source, dict) and support_source.get("kind") == "RESTRICTED_BEHAVIORAL_SUPPORT":
                    behavioral = model.get("behavioral_support")
                    if not isinstance(behavioral, dict) or behavioral.get("status") != "ACCEPTED":
                        findings.append("PASS 11 restricted behavioral support contract is missing or not ACCEPTED")
                    elif behavioral.get("provider_direct_promotion_authority") is not False:
                        findings.append("PASS 11 provider must not own promotion authority")
                operation_tree = gui.get("operation_tree") if isinstance(gui, dict) else None
                tree_ids: set[str] = set()
                def collect(nodes: Any) -> None:
                    if not isinstance(nodes, list):
                        return
                    for node in nodes:
                        if not isinstance(node, dict):
                            continue
                        if isinstance(node.get("operation_id"), str):
                            tree_ids.add(node["operation_id"])
                        collect(node.get("children"))
                collect(operation_tree)
                expected_ids = {str(item.get("operation_id")) for item in operations or [] if isinstance(item, dict)}
                if tree_ids != expected_ids:
                    findings.append("PASS 11 GUI operation tree must cover every operation exactly")
    if findings:
        raise VerificationError("Project-model validation failed.", details={"findings": findings})
    return {
        "schema_version": 2,
        "status": "PASS",
        "model_version": model.get("model_version"),
        "checks": ["project identity", "multi-operation uniqueness", "argument and path semantics", "GUI parity", "no-shell execution", "output detection", "runtime policy when applicable"],
    }
