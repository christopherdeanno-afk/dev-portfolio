"""Dependency-free validation for generated capability contracts."""

from __future__ import annotations

import re
from typing import Any

from .errors import VerificationError
from .gui_contract import validate_gui_contract


_HASH = re.compile(r"^[0-9a-f]{64}$")
_CONTROL_TYPES = {
    "checkbox": {"boolean"},
    "integer_spinner": {"integer"},
    "choice_select": {"string", "integer", "number"},
    "repeatable_text": {"string", "integer", "number", "path"},
    "file_path": {"path"},
    "numeric_entry": {"integer", "number"},
    "text_entry": {"string"},
}
_EMIT_POLICIES = {
    "emit_when_action_state_differs_from_default",
    "emit_required_or_nondefault_positional",
    "emit_required_optional",
    "omit_when_equal_to_default",
    "emit_when_nonmissing",
    "emit_repeated_flag_for_each_value",
}


def validate_capability_model(model: dict[str, Any]) -> dict[str, Any]:
    findings: list[str] = []
    if model.get("schema_version") != 2:
        findings.append("schema_version must equal 2")
    if model.get("model_version") != "0.5.0-dev5":
        findings.append("model_version must equal 0.5.0-dev5")
    if model.get("timestamp_policy") != "fixed_reproducible_package_timestamp_not_wall_clock":
        findings.append("timestamp_policy must declare fixed reproducible package time")
    program = model.get("program")
    if not isinstance(program, dict):
        findings.append("program must be an object")
    else:
        if program.get("language") != "python" or program.get("framework") != "argparse":
            findings.append("PASS 05 model must identify Python argparse")
        if not isinstance(program.get("source_sha256"), str) or not _HASH.fullmatch(program["source_sha256"]):
            findings.append("program.source_sha256 must be a lowercase SHA-256 digest")

    operations = model.get("operations")
    arguments: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    if not isinstance(operations, list) or len(operations) != 1:
        findings.append("operations must contain exactly one operation")
    else:
        operation = operations[0]
        raw_arguments = operation.get("arguments") if isinstance(operation, dict) else None
        if not isinstance(raw_arguments, list) or not raw_arguments:
            findings.append("operation.arguments must be a nonempty array")
        else:
            arguments = [argument for argument in raw_arguments if isinstance(argument, dict)]
            names: set[str] = set()
            option_flags: set[str] = set()
            for index, argument in enumerate(raw_arguments):
                prefix = f"arguments[{index}]"
                if not isinstance(argument, dict):
                    findings.append(f"{prefix} must be an object")
                    continue
                name = argument.get("name")
                if not isinstance(name, str) or not name:
                    findings.append(f"{prefix}.name must be a nonempty string")
                elif name in names:
                    findings.append(f"duplicate argument name: {name}")
                else:
                    names.add(name)
                flags = argument.get("flags")
                positional = argument.get("positional")
                if not isinstance(flags, list) or not flags or not all(isinstance(flag, str) and flag for flag in flags):
                    findings.append(f"{prefix}.flags must contain nonempty strings")
                elif positional is True:
                    if any(flag.startswith("-") for flag in flags):
                        findings.append(f"{prefix} positional flags cannot start with '-'")
                elif positional is False:
                    if any(not flag.startswith("-") for flag in flags):
                        findings.append(f"{prefix} optional flags must start with '-'")
                    for flag in flags:
                        if flag in option_flags:
                            findings.append(f"duplicate option flag: {flag}")
                        option_flags.add(flag)
                else:
                    findings.append(f"{prefix}.positional must be boolean")
                control = argument.get("control")
                value_type = argument.get("value_type")
                if control not in _CONTROL_TYPES:
                    findings.append(f"{prefix}.control is unsupported: {control!r}")
                elif value_type not in _CONTROL_TYPES[control]:
                    findings.append(f"{prefix} control {control!r} is incompatible with type {value_type!r}")
                if control == "choice_select" and not argument.get("choices"):
                    findings.append(f"{prefix} choice_select requires choices")
                if argument.get("emit_policy") not in _EMIT_POLICIES:
                    findings.append(f"{prefix}.emit_policy is invalid")
                if not isinstance(argument.get("default_is_explicit"), bool):
                    findings.append(f"{prefix}.default_is_explicit must be boolean")
                if not isinstance(argument.get("section_id"), str) or not argument.get("section_id"):
                    findings.append(f"{prefix}.section_id must be nonempty")
            raw_relationships = operation.get("relationships", []) if isinstance(operation, dict) else []
            if not isinstance(raw_relationships, list):
                findings.append("operation.relationships must be an array")
            else:
                relationships = [item for item in raw_relationships if isinstance(item, dict)]
                relation_ids: set[str] = set()
                all_names = {argument.get("name") for argument in arguments}
                member_membership: dict[str, str] = {}
                for index, relationship in enumerate(raw_relationships):
                    prefix = f"relationships[{index}]"
                    if not isinstance(relationship, dict):
                        findings.append(f"{prefix} must be an object")
                        continue
                    relation_id = relationship.get("relationship_id")
                    if not isinstance(relation_id, str) or not relation_id:
                        findings.append(f"{prefix}.relationship_id must be nonempty")
                    elif relation_id in relation_ids:
                        findings.append(f"duplicate relationship_id: {relation_id}")
                    else:
                        relation_ids.add(relation_id)
                    if relationship.get("kind") != "mutually_exclusive":
                        findings.append(f"{prefix}.kind must be mutually_exclusive")
                    if not isinstance(relationship.get("required"), bool):
                        findings.append(f"{prefix}.required must be boolean")
                    members = relationship.get("member_names")
                    if not isinstance(members, list) or len(members) < 2 or not all(isinstance(name, str) for name in members):
                        findings.append(f"{prefix}.member_names must contain at least two strings")
                    else:
                        for member in members:
                            if member not in all_names:
                                findings.append(f"{prefix} references unknown argument {member!r}")
                            if member in member_membership:
                                findings.append(f"argument {member!r} belongs to multiple mutex relationships")
                            member_membership[member] = str(relation_id)
                            matching = next((arg for arg in arguments if arg.get("name") == member), None)
                            if matching and matching.get("positional") is not False:
                                findings.append(f"mutex member {member!r} must be optional")
                            if matching and matching.get("mutually_exclusive_group_id") != relation_id:
                                findings.append(f"argument {member!r} mutex id does not match relationship")
            execution = operation.get("execution") if isinstance(operation, dict) else None
            if not isinstance(execution, dict):
                findings.append("operation.execution must be an object")
            else:
                if execution.get("shell") is not False:
                    findings.append("operation.execution.shell must be false")
                if execution.get("argv_order") != [argument.get("name") for argument in arguments]:
                    findings.append("operation.execution.argv_order must exactly match argument order")
                if execution.get("timeout_supervision") != "fresh_process_group_on_posix_with_descendant_termination":
                    findings.append("operation.execution.timeout_supervision must declare POSIX process-group descendant termination")
                if execution.get("cancellation") != "posix_process_group_terminate_then_kill":
                    findings.append("operation.execution.cancellation must declare process-group terminate-then-kill")

    safety = model.get("safety")
    if not isinstance(safety, dict):
        findings.append("safety must be an object")
    else:
        if safety.get("static_discovery_imports_target") is not False:
            findings.append("safety.static_discovery_imports_target must be false")
        if safety.get("generated_adapter_uses_shell") is not False:
            findings.append("safety.generated_adapter_uses_shell must be false")
        if safety.get("original_mutation_allowed") is not False:
            findings.append("safety.original_mutation_allowed must be false")

    if findings:
        raise VerificationError("Capability-model validation failed.", details={"findings": findings})
    gui_validation = validate_gui_contract(model.get("gui", {}), model)
    return {
        "schema_version": 2,
        "status": "PASS",
        "checks": [
            "root contract",
            "program identity and hash",
            "single operation",
            "argument uniqueness and flag shape",
            "control/type compatibility",
            "default and emission policies",
            "mutually exclusive relationship integrity",
            "argv ordering",
            "timeout and cancellation supervision contract",
            "GUI contract parity",
            "no-shell and immutable-original safety assertions",
        ],
        "gui_contract_validation": gui_validation,
    }
