"""Project capability and GUI-contract construction for PASS 06 and PASS 07 lanes."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from .capability import REPRODUCIBLE_TIMESTAMP
from .models import ProjectIntakeReceipt
from .project_discovery import ProjectParserSpec



def infer_lexical_path_type(argument: dict[str, Any]) -> bool:
    """Recognize conservative file/path destinations when argparse omits type=Path."""
    name = str(argument.get("name") or "").lower()
    help_text = str(argument.get("help") or "").lower()
    metavar = str(argument.get("metavar") or "").lower()
    exact_names = {"file", "files", "filename", "filenames", "path", "paths", "input_file", "input_files", "output_file", "output_files", "directory", "directories"}
    if name in exact_names:
        return True
    if metavar in {"file", "files", "path", "paths", "dir", "directory"}:
        return True
    return name.endswith(("_file", "_files", "_path", "_paths")) and any(token in help_text for token in ("file", "path", "directory"))

def infer_path_semantics(argument: dict[str, Any]) -> str | None:
    if argument.get("value_type") != "path":
        return None
    text = " ".join(str(argument.get(key) or "") for key in ("name", "help", "metavar")).lower()
    if any(token in text for token in ("output directory", "output_dir", "destination directory", "dest dir", "folder to create")):
        return "new_directory"
    if any(token in text for token in ("directory", "folder", "dir")):
        return "existing_directory"
    if any(token in text for token in ("output", "destination", "dest", "save", "write", "target")):
        return "new_file"
    return "existing_file"


def _relationships(parser_dict: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "relationship_id": group["group_id"],
            "kind": "mutually_exclusive",
            "required": group["required"],
            "member_names": group["member_names"],
            "section_id": group["section_id"],
            "user_message": ("Choose exactly one of: " if group["required"] else "Choose no more than one of: ") + ", ".join(group["member_names"]),
        }
        for group in parser_dict["mutually_exclusive_groups"]
    ]


def _sections(parser_dict: dict[str, Any]) -> list[dict[str, Any]]:
    by_section: dict[str, list[str]] = {}
    for argument in parser_dict["arguments"]:
        by_section.setdefault(argument["section_id"], []).append(argument["name"])
    sections: list[dict[str, Any]] = []
    if "general" in by_section:
        sections.append({"section_id": "general", "title": "General", "description": None, "argument_names": by_section.pop("general")})
    for group in parser_dict["argument_groups"]:
        names = by_section.pop(group["group_id"], [])
        if names:
            sections.append({"section_id": group["group_id"], "title": group["title"], "description": group["description"], "argument_names": names})
    if by_section:
        raise ValueError(f"Unknown GUI sections: {by_section}")
    return sections


def build_project_capability_model(
    receipt: ProjectIntakeReceipt,
    identity: dict[str, Any],
    project_spec: ProjectParserSpec,
    help_report: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Build the historical PASS 06 model contract for regression compatibility."""
    operations: list[dict[str, Any]] = []
    gui_operations: list[dict[str, Any]] = []
    facts: list[dict[str, Any]] = []
    selected_rules: list[dict[str, Any]] = []
    help_verified = bool(help_report and help_report.get("status") == "PASS")
    for operation in project_spec.operations:
        parser_dict = operation.parser.to_dict()
        arguments: list[dict[str, Any]] = []
        for raw in parser_dict["arguments"]:
            argument = dict(raw)
            if argument.get("value_type") == "string" and infer_lexical_path_type(argument):
                argument["value_type"] = "path"
                argument["control"] = "file_path_list" if argument.get("nargs") in {"*", "+"} or isinstance(argument.get("nargs"), int) else "file_path"
                argument.setdefault("evidence", []).append("bounded_inference:lexical_file_or_path_argument")
            path_semantics = infer_path_semantics(argument)
            if path_semantics:
                argument["path_semantics"] = path_semantics
            arguments.append(argument)
            facts.append({
                "fact_id": f"operation.{operation.operation_id}.argument.{argument['name']}",
                "category": "argument",
                "status": "verified" if help_verified else "observed",
                "value": argument,
                "evidence": argument.get("evidence", []) + ([f"runtime_help:{operation.operation_id}"] if help_verified else []),
            })
        relationships = _relationships(parser_dict)
        operation_record = {
            "operation_id": operation.operation_id,
            "display_name": operation.display_name,
            "description": operation.description,
            "command_path": list(operation.command_path),
            "arguments": arguments,
            "relationships": relationships,
            "execution": {
                "kind": identity["launch"]["kind"],
                "shell": False,
                "working_directory": "runtime_workspace",
                "stdout": "captured_text",
                "stderr": "captured_text",
                "exit_code": "captured_integer",
                "timeout_seconds_default": 300,
                "cancellation": "posix_process_group_terminate_then_kill",
                "output_detection": "workspace_before_after_sha256",
                "argv_order": [argument["name"] for argument in arguments],
            },
        }
        operations.append(operation_record)
        gui_operations.append({
            "operation_id": operation.operation_id,
            "display_name": operation.display_name,
            "description": operation.description,
            "sections": _sections(parser_dict),
            "relationships": relationships,
            "control_order": [argument["name"] for argument in arguments],
        })
        selected_rules.extend({"operation_id": operation.operation_id, **rule} for rule in operation.selected_rules)
    facts.insert(0, {
        "fact_id": "project.source.tree_sha256",
        "category": "evidence",
        "status": "verified",
        "value": receipt.source_tree_sha256,
        "evidence": [f"project_intake:{receipt.job_id}"],
    })
    public_launch = dict(identity["launch"])
    model = {
        "schema_version": 3,
        "model_version": "0.6.0-dev6",
        "generated_at_utc": REPRODUCIBLE_TIMESTAMP,
        "timestamp_policy": "fixed_reproducible_package_timestamp_not_wall_clock",
        "truth_status": "verified_project_help_surface" if help_verified else "observed_project_static_surface_only",
        "program": {
            "display_name": project_spec.prog or public_launch["display_command"],
            "source_name": receipt.source_name,
            "source_tree_sha256": receipt.source_tree_sha256,
            "language": "python",
            "framework": "argparse",
            "application_shape": "project_command_line_application",
            "runtime_requirement": identity["runtime_requirement"],
            "launch": public_launch,
        },
        "operations": operations,
        "gui": {
            "schema_version": 2,
            "runtime": "tkinter_standard_library_reusable_multi_operation",
            "layout": "operation_sidebar_with_sectioned_form",
            "operations": gui_operations,
            "validation_policy": "adapter_is_authoritative_before_preview_or_execution",
            "visual_verification_status": "NOT_PERFORMED",
        },
        "safety": {
            "input_boundary": receipt.boundary,
            "static_discovery_imports_target": False,
            "runtime_help_imports_or_executes_trusted_target": help_verified,
            "generated_adapter_uses_shell": False,
            "original_mutation_allowed": False,
            "network_isolation": False,
            "sandboxing": "not_implemented",
        },
        "evidence_summary": {
            "fact_count": len(facts),
            "source_file_count": receipt.source_file_count,
            "static_source_files_traced": len(project_spec.source_files),
            "operation_count": len(operations),
            "runtime_help": {
                "status": (help_report or {}).get("status", "NOT_RUN"),
                "operation_count": len((help_report or {}).get("operations", [])),
            },
        },
        "limitations": [
            "Trusted Linux Python project directories or safe ZIP archives only.",
            "Exactly one console-script entry point or one package __main__.py.",
            "One statically reachable ArgumentParser and at most one level of literal subcommands.",
            "Parser construction must use bounded direct calls or uniquely resolvable helper functions.",
            "Dynamic loops, plugin-loaded commands, nested subcommands, custom argparse actions, and root options combined with subcommands fail closed.",
            "Path semantics are bounded heuristics unless confirmed by an authorized execution probe.",
            "No kernel sandbox, hostile-program safety, network isolation, visual GUI verification, Windows/macOS support, or release-readiness claim.",
        ],
    }
    return model, model["gui"], facts, selected_rules


def upgrade_model_for_pass07(model: dict[str, Any]) -> dict[str, Any]:
    """Create the operational PASS 07 contract without mutating PASS 06 evidence."""
    upgraded = deepcopy(model)
    upgraded["schema_version"] = 4
    upgraded["model_version"] = "0.7.0-dev7"
    upgraded["truth_status"] = "verified_help_surface_pending_autonomous_probes" if upgraded["evidence_summary"]["runtime_help"]["status"] == "PASS" else "observed_static_surface_pending_autonomous_probes"
    upgraded["runtime_policy"] = {
        "schema_version": 1,
        "supervisor": "shared_bounded_execution_supervisor",
        "timeout_seconds": 300,
        "terminate_grace_seconds": 0.75,
        "max_stdout_bytes": 1_048_576,
        "max_stderr_bytes": 1_048_576,
        "live_streaming": True,
        "history_limit": 100,
        "workspace_snapshot": "file_sha256_before_after",
    }
    upgraded["output_interpretation"] = {
        "schema_version": 1,
        "classifiers": ["empty", "plain_text", "traceback", "json", "json_lines", "table", "image", "audio", "video", "binary", "unknown"],
        "unknown_output_fallback": "raw_text_and_file_metadata",
        "executes_output_files": False,
    }
    upgraded["gui"]["schema_version"] = 3
    upgraded["gui"]["runtime"] = "tkinter_shared_pass07_runtime"
    upgraded["gui"]["layout"] = "scrollable_operation_form_with_live_and_structured_results"
    upgraded["gui"]["features"] = ["scrollable_sections", "live_stdout", "live_stderr", "structured_results", "generated_file_metadata", "saved_presets", "bounded_execution_history", "cancel"]
    for operation in upgraded["operations"]:
        operation["execution"].update({
            "stdout": "live_bounded_stream_and_capture",
            "stderr": "live_bounded_stream_and_capture",
            "supervisor": "shared_bounded_execution_supervisor",
            "output_interpretation": "bounded_signature_suffix_and_preview",
            "history": "bounded_local_runtime_state",
        })
    upgraded["evidence_summary"]["autonomous_probes"] = {"status": "NOT_RUN", "total": 0, "passed": 0, "failed": 0, "inconclusive": 0}
    upgraded["limitations"] = [
        item for item in upgraded["limitations"] if not item.startswith("Path semantics are bounded heuristics")
    ] + [
        "Autonomous probes are bounded and may be inconclusive when generic synthesized data is not semantically sufficient.",
        "Output interpretation uses bounded previews and never executes output files.",
        "Live streaming is byte-limited; complete output is not retained after a configured ceiling.",
    ]
    return upgraded


def apply_pass07_probe_evidence(model: dict[str, Any], probe_report: dict[str, Any]) -> dict[str, Any]:
    updated = deepcopy(model)
    summary = probe_report.get("summary", {})
    updated["evidence_summary"]["autonomous_probes"] = {
        "status": probe_report.get("status", "UNKNOWN"),
        "total": summary.get("total", 0),
        "passed": summary.get("passed", 0),
        "failed": summary.get("failed", 0),
        "inconclusive": summary.get("inconclusive", 0),
        "target_minimum_successes": summary.get("target_minimum_successes", 0),
    }
    if probe_report.get("status") == "PASS" and summary.get("target_minimum_successes", 0) > 0:
        updated["truth_status"] = "autonomously_verified_bounded_project_surface"
    elif probe_report.get("status") == "PASS":
        updated["truth_status"] = "adapter_contract_verified_target_probe_inconclusive"
    else:
        updated["truth_status"] = "autonomous_probe_failure"
    return updated


def upgrade_model_for_pass08(model: dict[str, Any], identity: dict[str, Any]) -> dict[str, Any]:
    """Advance the operational model for unchanged external distribution layouts."""
    upgraded = deepcopy(model)
    upgraded["schema_version"] = 5
    upgraded["model_version"] = "0.8.0-dev8"
    upgraded["program"]["distribution"] = deepcopy(identity.get("distribution", {}))
    upgraded["program"]["dependency_contract"] = deepcopy(identity.get("dependency_contract", {}))
    upgraded["program"]["entry_point_catalog"] = deepcopy(identity.get("entry_point_catalog", []))
    upgraded["program"]["selected_entry_point_source"] = identity.get("selected_entry_point_source")
    upgraded["gui"]["schema_version"] = 4
    upgraded["gui"]["runtime"] = "tkinter_shared_pass08_external_distribution_runtime"
    upgraded["external_distribution_policy"] = {
        "schema_version": 1,
        "accepted_layouts": ["source_project", "wheel_distribution"],
        "entry_point_selection": "exactly_one_or_explicit_name",
        "static_discovery_imports_target": False,
        "dependency_installation": "not_performed",
        "dependency_execution_mode": identity.get("dependency_contract", {}).get("mode", "unknown_host_environment"),
        "foreign_source_mutation_allowed": False,
    }
    upgraded["evidence_summary"]["distribution_layout"] = identity.get("distribution", {}).get("layout", "source_project")
    upgraded["limitations"] = [
        item for item in upgraded["limitations"]
        if not item.startswith("Exactly one console-script entry point")
        and not item.startswith("Parser construction must use")
        and not item.startswith("Dynamic loops")
    ] + [
        "A distribution with multiple console scripts requires an explicit entry-point selection.",
        "PASS 08 recognizes unchanged source-project and unpacked wheel/installed-distribution layouts but does not install dependencies.",
        "Bounded static expansion supports version-action omission, store_const flag controls, argparse.FileType path controls, explicit parse_args argv, optional positional mutex members, runtime-default omission, and known conditional parser construction.",
        "Nested subcommands, custom ArgumentParser subclasses, unresolved dynamic choices, plugin-loaded commands, and arbitrary parser loops still fail closed.",
        "Declared third-party dependencies must already exist in the execution environment; the wrapper does not vendor or resolve them.",
    ]
    return upgraded


def upgrade_model_for_pass09(model: dict[str, Any]) -> dict[str, Any]:
    """Promote a model into the historical coherent PASS 09 contract."""
    from .contracts import EVIDENCE_PRECEDENCE

    upgraded = deepcopy(model)
    upgraded["schema_version"] = 6
    upgraded["model_version"] = "0.9.0-dev9"
    upgraded["gui"]["schema_version"] = 5
    upgraded["gui"]["runtime"] = "tkinter_shared_pass09_canonical_runtime"
    upgraded["coherence_contract"] = {
        "schema_version": 1,
        "pass_id": "PASS_09_WHOLE_PROJECT_COHERENCE",
        "canonical_execution_owner": "execution_supervisor.run_supervised_or_ExecutionSession",
        "canonical_packaging_owner": "package_integrity.finalize_package",
        "preview_execution_argv_policy": "same_adapter_build_argv_function",
        "evidence_precedence": list(EVIDENCE_PRECEDENCE),
        "contradiction_policy": "retain_and_block_silent_overwrite",
        "disagreement_routing": "real_ingestion_counterexample_bridge",
        "automatic_real_ingestion_rule_promotion": False,
        "historical_compatibility": "PASS_01_through_PASS_08_artifacts_remain_immutable_evidence",
    }
    for operation in upgraded.get("operations", []):
        execution = operation.setdefault("execution", {})
        execution["supervisor"] = "shared_bounded_execution_supervisor"
        execution["preview_argv_source"] = "generated_adapter.build_argv"
        execution["executed_argv_source"] = "generated_adapter.build_argv"
    upgraded["limitations"] = [
        item for item in upgraded.get("limitations", [])
        if not item.startswith("A distribution with multiple console scripts")
    ] + [
        "A distribution with multiple console scripts requires an explicit entry-point selection or a future wrap-all operation catalog.",
        "Real-ingestion disagreements are retained as structured counterexamples, but PASS 09 does not autonomously promote repairs from them.",
        "A supplementary autonomous integration engine remains future work after the generic static/runtime engine is exhausted.",
    ]
    return upgraded


def upgrade_model_for_pass10(model: dict[str, Any]) -> dict[str, Any]:
    """Promote a model into the historical experimental PASS 10 contract."""
    upgraded = deepcopy(model)
    upgraded["schema_version"] = 7
    upgraded["model_version"] = "0.10.0-dev10"
    upgraded["gui"]["schema_version"] = 6
    upgraded["gui"]["runtime"] = "tkinter_shared_pass10_behavioral_challenger_compatible_runtime"
    coherence = upgraded.setdefault("coherence_contract", {})
    coherence.update({
        "pass_id": "PASS_10_BEHAVIORAL_CHALLENGER",
        "behavioral_provider_contract": "canonical_facts_models_evidence_no_direct_promotion",
        "behavioral_provider_default": "DISABLED",
        "behavioral_provider_promotion_authority": False,
        "historical_compatibility": "PASS_01_through_PASS_09_artifacts_remain_immutable_evidence",
    })
    upgraded["behavioral_provider_policy"] = {
        "schema_version": 1,
        "default_enabled": False,
        "trusted_target_required": True,
        "max_probe_budget": 200,
        "target_mutation_allowed": False,
        "dependency_installation": "not_performed",
        "direct_rule_promotion": False,
        "customer_package_inclusion": "only_explicit_experimental_preview",
    }
    upgraded["limitations"] = [
        item for item in upgraded.get("limitations", [])
        if "supplementary autonomous integration engine remains future work" not in item
    ] + [
        "The PASS 10 behavioral challenger is experimental, disabled by default, and cannot promote support claims directly.",
        "Behavioral help and low-risk probes may infer an incomplete surface and do not replace independent static or holdout verification.",
    ]
    return upgraded


def _operation_tree(operations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build deterministic hierarchical navigation from canonical command paths."""
    roots: dict[str, dict[str, Any]] = {}
    for operation in operations:
        operation_id = str(operation["operation_id"])
        path = list(operation.get("command_path", [])) or [operation_id]
        cursor = roots
        for index, token in enumerate(path):
            node = cursor.setdefault(token, {
                "node_id": ".".join(path[: index + 1]),
                "label": token.replace("-", " ").title(),
                "operation_id": None,
                "children": {},
            })
            if index == len(path) - 1:
                node["operation_id"] = operation_id
                node["label"] = str(operation.get("display_name") or node["label"])
            cursor = node["children"]

    def serialize(nodes: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        rows = []
        for key in sorted(nodes):
            node = nodes[key]
            rows.append({
                "node_id": node["node_id"],
                "label": node["label"],
                "operation_id": node["operation_id"],
                "children": serialize(node["children"]),
            })
        return rows

    return serialize(roots)


def upgrade_static_model_for_pass12(model: dict[str, Any]) -> dict[str, Any]:
    """Advance any current coherent wrapper into the PASS 12 GUI-validation contract."""
    from .contracts import CURRENT_GUI_SCHEMA, CURRENT_PASS_ID, CURRENT_PROJECT_MODEL_SCHEMA, CURRENT_VERSION

    upgraded = deepcopy(model)
    upgraded["schema_version"] = CURRENT_PROJECT_MODEL_SCHEMA
    upgraded["model_version"] = CURRENT_VERSION
    upgraded["gui"]["schema_version"] = CURRENT_GUI_SCHEMA
    upgraded["gui"]["runtime"] = "tkinter_shared_pass12_operationally_validated_runtime"
    upgraded["gui"]["operation_tree"] = _operation_tree(upgraded.get("operations", []))
    max_depth = max((len(item.get("command_path", [])) for item in upgraded.get("operations", [])), default=0)
    upgraded["gui"]["navigation_mode"] = "hierarchical_operation_tree" if max_depth > 1 else "operation_selector"
    upgraded["gui"]["validation_contract"] = {
        "schema_version": 1,
        "required_field_focus": True,
        "preview_execution_argv_identity": True,
        "preset_round_trip": True,
        "keyboard_shortcuts": ["Control-Return", "Control-p", "Control-s", "Escape"],
        "virtual_display_evidence": "required_for_pass12_representatives",
        "formal_accessibility_claim": False,
        "human_usability_claim": False,
    }
    coherence = upgraded.setdefault("coherence_contract", {})
    coherence.update({
        "pass_id": CURRENT_PASS_ID,
        "behavioral_reconciliation_contract": "deterministic_static_behavioral_outcomes",
        "behavioral_promotion_owner": "behavioral_promotion_gate_v1",
        "behavioral_provider_promotion_authority": False,
        "gui_runtime_owner": "schema_driven_tk_runtime_v12",
        "historical_compatibility": "PASS_01_through_PASS_11_artifacts_remain_immutable_evidence",
    })
    upgraded["support_source"] = {
        "schema_version": 1,
        "kind": "STATIC_VERIFIED",
        "behavioral_provider_default": "DISABLED",
        "provider_direct_promotion_authority": False,
    }
    return upgraded


def upgrade_static_model_for_pass11(model: dict[str, Any]) -> dict[str, Any]:
    """Compatibility alias retained for callers migrating to the PASS 12 current model."""
    return upgrade_static_model_for_pass12(model)


def upgrade_model_for_pass12(model: dict[str, Any], promotion: dict[str, Any]) -> dict[str, Any]:
    """Advance an independently accepted behavioral model into PASS 12."""
    if promotion.get("status") != "ACCEPTED":
        raise ValueError("PASS 12 model upgrade requires an ACCEPTED promotion decision")
    upgraded = upgrade_static_model_for_pass12(model)
    upgraded["truth_status"] = "restricted_behavioral_support_accepted"
    upgraded["support_source"] = {
        "schema_version": 1,
        "kind": "RESTRICTED_BEHAVIORAL_SUPPORT",
        "behavioral_provider_default": "DISABLED",
        "provider_direct_promotion_authority": False,
    }
    upgraded["behavioral_support"] = {
        "schema_version": 2,
        "status": "ACCEPTED",
        "support_source": "RESTRICTED_BEHAVIORAL_SUPPORT",
        "authority_id": promotion["authority_id"],
        "promotion_digest": promotion["promotion_digest"],
        "claim_id": promotion["claim"]["claim_id"],
        "target_tree_sha256": promotion["claim"]["target_tree_sha256"],
        "provider_direct_promotion_authority": False,
        "repeated_discovery_count": promotion["claim"]["repeated_discovery_count"],
        "positive_execution_count": promotion["claim"]["positive_execution_count"],
        "negative_probe_count": promotion["claim"]["negative_probe_count"],
        "holdout_execution_count": promotion["claim"]["holdout_execution_count"],
        "support_boundary": promotion["claim"]["support_boundary"],
    }
    upgraded["limitations"] = [
        item for item in upgraded.get("limitations", [])
        if "PASS 10 behavioral challenger is experimental" not in item
    ] + [
        "Behavioral support is restricted to the exact retained target tree hash and declared support boundary.",
        "Behavioral promotion does not establish general framework support, hostile-target safety, dependency portability, or visual GUI certification.",
    ]
    return upgraded



def upgrade_model_for_pass11(model: dict[str, Any], promotion: dict[str, Any]) -> dict[str, Any]:
    """Compatibility alias retained for callers migrating to the PASS 12 current model."""
    return upgrade_model_for_pass12(model, promotion)
