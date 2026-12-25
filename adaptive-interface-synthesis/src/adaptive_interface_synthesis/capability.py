"""Fact mapping and capability-model construction."""

from __future__ import annotations

from typing import Any

from .models import IntakeReceipt, ParserSpec


REPRODUCIBLE_TIMESTAMP = "1980-01-01T00:00:00Z"


def _public_help_summary(help_probe: dict[str, Any] | None) -> dict[str, Any]:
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


def build_facts(receipt: IntakeReceipt, identity: dict[str, Any], parser: ParserSpec, *, help_probe: dict[str, Any] | None) -> list[dict[str, Any]]:
    facts: list[dict[str, Any]] = [
        {
            "fact_id": "program.language.python",
            "category": "program",
            "status": "verified",
            "value": "python",
            "evidence": identity["language_evidence"],
        },
        {
            "fact_id": "program.framework.argparse",
            "category": "program",
            "status": "verified",
            "value": "argparse",
            "evidence": identity["framework_evidence"],
        },
        {
            "fact_id": "program.source.sha256",
            "category": "evidence",
            "status": "verified",
            "value": receipt.source_sha256,
            "evidence": [f"intake_receipt:{receipt.job_id}"],
        },
    ]
    help_verified = bool(help_probe and help_probe.get("status") == "PASS")
    for argument in parser.arguments:
        facts.append(
            {
                "fact_id": f"argument.{argument.name}",
                "category": "argument",
                "status": "verified" if help_verified else "observed",
                "value": argument.to_dict(),
                "evidence": argument.evidence + ([f"help_probe:{receipt.job_id}"] if help_verified else []),
                "limitation": None if help_verified else "Static AST observation was not dynamically cross-checked.",
            }
        )
    for group in parser.argument_groups:
        facts.append(
            {
                "fact_id": f"argument_group.{group.group_id}",
                "category": "layout_relationship",
                "status": "observed",
                "value": group.to_dict(),
                "evidence": [f"source:{receipt.source_name}:line:{group.line}", "ast:add_argument_group"],
            }
        )
    for group in parser.mutually_exclusive_groups:
        facts.append(
            {
                "fact_id": f"relationship.{group.group_id}",
                "category": "argument_relationship",
                "status": "verified" if help_verified else "observed",
                "value": group.to_dict(),
                "evidence": [f"source:{receipt.source_name}:line:{group.line}", "ast:add_mutually_exclusive_group"],
            }
        )
    return facts


def build_capability_model(
    receipt: IntakeReceipt,
    identity: dict[str, Any],
    parser: ParserSpec,
    facts: list[dict[str, Any]],
    gui_contract: dict[str, Any],
    *,
    help_probe: dict[str, Any] | None,
) -> dict[str, Any]:
    dynamic_verified = bool(help_probe and help_probe.get("status") == "PASS")
    relationships = list(gui_contract["relationships"])
    return {
        "schema_version": 2,
        "model_version": "0.5.0-dev5",
        "generated_at_utc": REPRODUCIBLE_TIMESTAMP,
        "timestamp_policy": "fixed_reproducible_package_timestamp_not_wall_clock",
        "truth_status": "verified_bounded_help_surface" if dynamic_verified else "observed_static_surface_only",
        "program": {
            "display_name": parser.prog or receipt.source_name.removesuffix(".py"),
            "source_name": receipt.source_name,
            "source_sha256": receipt.source_sha256,
            "language": identity["language"],
            "framework": identity["framework"],
            "application_shape": identity["application_shape"],
            "runtime_requirement": identity["runtime_requirement"],
        },
        "operations": [
            {
                "operation_id": "root",
                "display_name": parser.prog or "Run",
                "description": parser.description or "Generated interface for the discovered command-line operation.",
                "arguments": [argument.to_dict() for argument in parser.arguments],
                "relationships": relationships,
                "execution": {
                    "kind": "python_script",
                    "argv_order": [argument.name for argument in parser.arguments],
                    "shell": False,
                    "working_directory": "original_program",
                    "stdout": "captured_text",
                    "stderr": "captured_text",
                    "exit_code": "captured_integer",
                    "timeout_seconds_default": 300,
                    "cancellation": "posix_process_group_terminate_then_kill",
                    "timeout_supervision": "fresh_process_group_on_posix_with_descendant_termination",
                    "default_emission": "optional values equal to nonrequired defaults are omitted",
                },
            }
        ],
        "gui": gui_contract,
        "safety": {
            "input_boundary": "trusted_single_file_python_argparse_pass05",
            "static_discovery_imports_target": False,
            "generated_adapter_uses_shell": False,
            "original_mutation_allowed": False,
            "network_isolation": False,
            "sandboxing": "not_implemented",
        },
        "evidence_summary": {
            "fact_count": len(facts),
            "control_rule_selection": "retained_in_verified_rules/verified_rules.json",
            "dynamic_help_probe": _public_help_summary(help_probe),
            "mutation_campaign": "multi_operator_internal_report_only_when_explicitly_authorized",
            "evolution_campaign": "bounded_population_internal_report_only_when_explicitly_authorized",
        },
        "limitations": [
            "Exactly one regular UTF-8 Python source file.",
            "Exactly one statically recognizable argparse.ArgumentParser.",
            "Literal argument groups and parser/group-level mutually exclusive groups are supported; subcommands are not.",
            "No custom actions, dynamic argument construction, imported parser factories, optional nargs='?', or nested mutex-inside-mutex construction.",
            "Generated execution is not sandboxed and is restricted to programs the operator trusts.",
            "On POSIX hosts, timeout and GUI cancellation target the generated process group; this is not a container or kernel sandbox.",
            "Linux is the only tested host boundary for this pass.",
            "The GUI requires a Python installation with tkinter available.",
            "GUI contract structure is verified, but visual desktop behavior and accessibility conformance are not.",
        ],
    }
