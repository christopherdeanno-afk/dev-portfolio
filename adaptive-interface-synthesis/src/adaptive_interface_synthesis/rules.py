"""Bounded fact-to-control candidate generation and deterministic selection."""

from __future__ import annotations

from dataclasses import replace
from typing import Any, Callable

from .errors import DiscoveryError
from .models import ArgumentSpec, ParserSpec


Predicate = Callable[[ArgumentSpec], bool]


_RULES: tuple[dict[str, Any], ...] = (
    {
        "rule_id": "control.boolean.checkbox.v2",
        "priority": 100,
        "condition": "argument.action in {store_true, store_false, store_const}",
        "control": "checkbox",
        "predicate": lambda argument: argument.action in {"store_true", "store_false", "store_const"},
    },
    {
        "rule_id": "control.count.spinner.v2",
        "priority": 95,
        "condition": "argument.action == count",
        "control": "integer_spinner",
        "predicate": lambda argument: argument.action == "count",
    },
    {
        "rule_id": "control.choices.select.v2",
        "priority": 90,
        "condition": "argument.choices is nonempty",
        "control": "choice_select",
        "predicate": lambda argument: bool(argument.choices),
    },
    {
        "rule_id": "control.repeatable.path.v1",
        "priority": 84,
        "condition": "argument.value_type == path and argument is repeated or fixed-multiple",
        "control": "repeatable_path",
        "predicate": lambda argument: argument.value_type == "path" and (argument.action == "append" or argument.nargs in {"*", "+"} or isinstance(argument.nargs, int)),
    },
    {
        "rule_id": "control.repeatable.text.v3",
        "priority": 82,
        "condition": "argument.action == append or argument.nargs is repeated or fixed-multiple",
        "control": "repeatable_text",
        "predicate": lambda argument: argument.action == "append" or argument.nargs in {"*", "+"} or isinstance(argument.nargs, int),
    },
    {
        "rule_id": "control.path.file.v2",
        "priority": 70,
        "condition": "argument.value_type == path",
        "control": "file_path",
        "predicate": lambda argument: argument.value_type == "path",
    },
    {
        "rule_id": "control.numeric.entry.v2",
        "priority": 60,
        "condition": "argument.value_type in {integer, number}",
        "control": "numeric_entry",
        "predicate": lambda argument: argument.value_type in {"integer", "number"},
    },
    {
        "rule_id": "control.string.entry.v2",
        "priority": 10,
        "condition": "argument.value_type == string",
        "control": "text_entry",
        "predicate": lambda argument: argument.value_type == "string",
    },
)


def select_controls(parser: ParserSpec) -> tuple[ParserSpec, list[dict[str, Any]]]:
    selected_arguments: list[ArgumentSpec] = []
    reports: list[dict[str, Any]] = []
    for argument in parser.arguments:
        candidates = [rule for rule in _RULES if rule["predicate"](argument)]
        if not candidates:
            raise DiscoveryError(
                f"No bounded GUI control rule matched argument {argument.name!r}.",
                details={"argument": argument.to_dict()},
            )
        candidates.sort(key=lambda rule: (-int(rule["priority"]), str(rule["rule_id"])))
        winner = candidates[0]
        selected_arguments.append(replace(argument, control=str(winner["control"])))
        reports.append(
            {
                "argument": argument.name,
                "status": "selected",
                "selected_rule_id": winner["rule_id"],
                "selected_control": winner["control"],
                "selection_reason": "highest-priority applicable bounded rule",
                "evidence": argument.evidence,
                "relationship_context": {
                    "section_id": argument.section_id,
                    "mutually_exclusive_group_id": argument.mutually_exclusive_group_id,
                    "emit_policy": argument.emit_policy,
                },
                "candidates": [
                    {
                        "rule_id": candidate["rule_id"],
                        "priority": candidate["priority"],
                        "condition": candidate["condition"],
                        "control": candidate["control"],
                        "disposition": "selected" if candidate is winner else "rejected_lower_precedence",
                    }
                    for candidate in candidates
                ],
                "truth_boundary": "Selected from static argument facts; visual usability remains unverified on a real desktop.",
            }
        )
    return replace(parser, arguments=selected_arguments), reports


def rule_catalog() -> list[dict[str, Any]]:
    return [{key: value for key, value in rule.items() if key != "predicate"} for rule in _RULES]
