"""Deterministic static/behavioral reconciliation for PASS 11."""
from __future__ import annotations
from typing import Any

from .claims import ReconciliationOutcome


def _arguments_from_static(operation: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["name"]: item for item in operation.get("parser", {}).get("arguments", [])}


def _arguments_from_behavior(operation: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["name"]: item for item in operation.get("arguments", [])}


def reconcile_behavioral_with_static(behavioral: dict[str, Any], static_spec: dict[str, Any] | None) -> dict[str, Any]:
    behavior_ops = {item["operation_id"]: item for item in behavioral.get("operations", [])}
    if not behavior_ops:
        return {
            "schema_version": 2,
            "status": ReconciliationOutcome.INSUFFICIENT_EVIDENCE.value,
            "agreements": [],
            "supplements": [],
            "disagreements": [],
            "promotion_allowed": False,
            "policy": "No operation surface exists to reconcile.",
        }
    if static_spec is None:
        return {
            "schema_version": 2,
            "status": ReconciliationOutcome.BEHAVIORAL_SUPPLEMENT.value,
            "agreements": [],
            "supplements": [
                {
                    "operation_id": operation_id,
                    "kind": "behavioral_operation_surface",
                    "reason": "no bounded static surface was available",
                }
                for operation_id in sorted(behavior_ops)
            ],
            "disagreements": [],
            "promotion_allowed": False,
            "policy": "Behavioral-only evidence may be considered by an independent promotion gate; the provider itself cannot promote it.",
        }
    static_ops = {item["operation_id"]: item for item in static_spec.get("operations", [])}
    agreements: list[dict[str, Any]] = []
    supplements: list[dict[str, Any]] = []
    disagreements: list[dict[str, Any]] = []
    for operation_id in sorted(set(static_ops) | set(behavior_ops)):
        static = static_ops.get(operation_id)
        behavioral_op = behavior_ops.get(operation_id)
        if static is None:
            supplements.append({"operation_id": operation_id, "kind": "behavioral_operation_only"})
            continue
        if behavioral_op is None:
            supplements.append({"operation_id": operation_id, "kind": "static_operation_only"})
            continue
        static_args = _arguments_from_static(static)
        behavior_args = _arguments_from_behavior(behavioral_op)
        static_names = set(static_args)
        behavior_names = set(behavior_args)
        if static_names != behavior_names:
            disagreements.append({
                "operation_id": operation_id,
                "kind": "argument_presence",
                "static_only": sorted(static_names - behavior_names),
                "behavioral_only": sorted(behavior_names - static_names),
            })
            continue
        mismatches: list[dict[str, Any]] = []
        for name in sorted(static_names):
            left = static_args[name]
            right = behavior_args[name]
            left_flags = set(left.get("flags", []))
            right_flags = set(right.get("flags", []))
            left_choices = left.get("choices")
            right_choices = right.get("choices")
            if left_flags != right_flags:
                mismatches.append({"argument": name, "field": "flags", "static": sorted(left_flags), "behavioral": sorted(right_flags)})
            if left_choices is not None and right_choices is not None and list(left_choices) != list(right_choices):
                mismatches.append({"argument": name, "field": "choices", "static": list(left_choices), "behavioral": list(right_choices)})
        if mismatches:
            disagreements.append({"operation_id": operation_id, "kind": "argument_contract", "mismatches": mismatches})
        else:
            agreements.append({"operation_id": operation_id, "kind": "argument_surface", "argument_count": len(static_args)})
    if disagreements:
        status = ReconciliationOutcome.UNRESOLVED_CONTRADICTION.value
    elif supplements:
        kinds = {item["kind"] for item in supplements}
        if kinds == {"static_operation_only"}:
            status = ReconciliationOutcome.STATIC_SUPPLEMENT.value
        elif "behavioral_operation_only" in kinds:
            status = ReconciliationOutcome.BEHAVIORAL_SUPPLEMENT.value
        else:
            status = ReconciliationOutcome.BEHAVIORAL_SUPPLEMENT.value
    else:
        status = ReconciliationOutcome.AGREEMENT.value
    return {
        "schema_version": 2,
        "status": status,
        "agreements": agreements,
        "supplements": supplements,
        "disagreements": disagreements,
        "promotion_allowed": False,
        "policy": "Contradictions are retained and block promotion; supplements require independent repeatability, negative, holdout, regression, and transactional promotion evidence.",
    }
