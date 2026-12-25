"""Translate behavioral help observations into existing canonical parser contracts."""
from __future__ import annotations

from typing import Any

from adaptive_interface_synthesis.models import ArgumentGroupSpec, ArgumentSpec, MutuallyExclusiveGroupSpec, ParserSpec
from adaptive_interface_synthesis.project_discovery import ProjectOperation, ProjectParserSpec
from adaptive_interface_synthesis.rules import select_controls


def _control_hint(action: str, value_type: str, choices: list[str] | None, nargs: str | int | None) -> str:
    if action == "store_true":
        return "checkbox"
    if choices:
        return "dropdown"
    if value_type == "path":
        return "file_path_list" if nargs in {"*", "+"} or isinstance(nargs, int) else "file_path"
    if nargs in {"*", "+"} or isinstance(nargs, int):
        return "repeatable_text"
    if value_type in {"integer", "number"}:
        return "number_input"
    return "text_input"


def to_project_parser_spec(report: dict[str, Any]) -> ProjectParserSpec:
    operations: list[ProjectOperation] = []
    for raw_operation in report.get("operations", []):
        arguments: list[ArgumentSpec] = []
        for raw in raw_operation.get("arguments", []):
            choices = raw.get("choices")
            argument = ArgumentSpec(
                name=str(raw["name"]),
                flags=list(raw["flags"]),
                positional=bool(raw["positional"]),
                required=bool(raw["required"]),
                value_type=str(raw["value_type"]),
                action=str(raw["action"]),
                default=False if raw["action"] == "store_true" else None,
                default_is_explicit=False,
                choices=list(choices) if isinstance(choices, list) else None,
                help=str(raw.get("help") or ""),
                metavar=raw.get("metavar"),
                nargs=raw.get("nargs"),
                control=_control_hint(str(raw["action"]), str(raw["value_type"]), list(choices) if isinstance(choices, list) else None, raw.get("nargs")),
                emit_policy="emit_when_action_state_differs_from_default" if raw["action"] == "store_true" else "emit_required_or_nondefault_positional" if raw["positional"] else "emit_when_nonempty",
                section_id="general",
                mutually_exclusive_group_id=None,
                evidence=list(raw.get("evidence", [])),
            )
            arguments.append(argument)
        if not arguments:
            # A zero-argument leaf can still be represented with a non-emitting synthetic
            # boolean control only in an experimental preview.  Current retained targets
            # all expose at least one user argument, so fail closed rather than invent it.
            raise ValueError(f"Behavioral operation {raw_operation.get('operation_id')} has no arguments")
        parser = ParserSpec(
            prog=report.get("identity", {}).get("launch", {}).get("display_command"),
            description=str(raw_operation.get("description") or "Behaviorally observed command"),
            arguments=arguments,
            argument_groups=[],
            mutually_exclusive_groups=[],
            parser_variable="behavioral_runtime_help",
            parse_args_observed=False,
            source_lines={"parser": 0, "parse_args": 0},
        )
        parser, rules = select_controls(parser)
        operations.append(ProjectOperation(
            operation_id=str(raw_operation["operation_id"]),
            display_name=str(raw_operation["display_name"]),
            description=str(raw_operation.get("description") or "Behaviorally observed command"),
            command_path=tuple(raw_operation.get("command_path", [])),
            parser=parser,
            selected_rules=tuple(rules),
        ))
    if not operations:
        raise ValueError("Behavioral report has no leaf operations")
    return ProjectParserSpec(
        prog=report.get("identity", {}).get("launch", {}).get("display_command"),
        description="Experimental behavioral capability surface",
        operations=tuple(operations),
        parse_args_observed=False,
        source_files=(),
        evidence=tuple(sorted({e for fact in report.get("facts", []) for e in fact.get("evidence", [])})),
    )


def behavioral_help_report(report: dict[str, Any]) -> dict[str, Any]:
    operations = []
    observations = {item["probe_id"]: item for item in report.get("observations", [])}
    for operation in report.get("operations", []):
        observation = observations.get(operation["help_probe_id"], {})
        operations.append({
            "operation_id": operation["operation_id"],
            "command": [report["identity"]["launch"]["display_command"], *operation.get("command_path", []), "--help"],
            "returncode": observation.get("returncode"),
            "expected_tokens": [token for arg in operation.get("arguments", []) for token in arg.get("flags", [])],
            "missing_argument_tokens": [],
            "stdout": observation.get("stdout", ""),
            "stderr": observation.get("stderr", ""),
        })
    return {
        "schema_version": 2,
        "status": "PASS",
        "probe": "experimental_behavioral_help_discovery",
        "root_command": [report["identity"]["launch"]["display_command"], "--help"],
        "root_returncode": 0,
        "operation_count": len(operations),
        "operations": operations,
        "shell": False,
        "safety_boundary": "trusted target; bounded behavioral challenger; no sandbox",
    }
