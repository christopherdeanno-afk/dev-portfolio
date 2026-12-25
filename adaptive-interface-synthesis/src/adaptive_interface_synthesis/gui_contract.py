"""Build and validate the deterministic GUI contract emitted beside the GUI runtime."""

from __future__ import annotations

from typing import Any

from .errors import VerificationError
from .models import ParserSpec


GENERAL_SECTION_ID = "general"


def build_gui_contract(parser: ParserSpec) -> dict[str, Any]:
    sections: list[dict[str, Any]] = []
    by_section: dict[str, list[str]] = {}
    for argument in parser.arguments:
        by_section.setdefault(argument.section_id, []).append(argument.name)
    if GENERAL_SECTION_ID in by_section:
        sections.append(
            {
                "section_id": GENERAL_SECTION_ID,
                "title": "General",
                "description": None,
                "argument_names": by_section.pop(GENERAL_SECTION_ID),
            }
        )
    for group in parser.argument_groups:
        names = by_section.pop(group.group_id, [])
        if names:
            sections.append(
                {
                    "section_id": group.group_id,
                    "title": group.title,
                    "description": group.description,
                    "argument_names": names,
                }
            )
    if by_section:
        raise VerificationError("GUI contract has arguments assigned to unknown sections.", details={"sections": by_section})
    relationships = [
        {
            "relationship_id": group.group_id,
            "kind": "mutually_exclusive",
            "required": group.required,
            "member_names": group.member_names,
            "section_id": group.section_id,
            "user_message": (
                "Choose exactly one of: " if group.required else "Choose no more than one of: "
            ) + ", ".join(group.member_names),
        }
        for group in parser.mutually_exclusive_groups
    ]
    return {
        "schema_version": 1,
        "runtime": "tkinter_standard_library",
        "layout": "sectioned_single_operation_form",
        "sections": sections,
        "relationships": relationships,
        "control_order": [argument.name for argument in parser.arguments],
        "validation_policy": "adapter_is_authoritative_before_preview_or_execution",
        "visual_verification_status": "NOT_PERFORMED",
    }


def validate_gui_contract(contract: dict[str, Any], model: dict[str, Any]) -> dict[str, Any]:
    findings: list[str] = []
    if contract.get("schema_version") != 1:
        findings.append("GUI contract schema_version must equal 1")
    operations = model.get("operations")
    arguments = operations[0].get("arguments", []) if isinstance(operations, list) and len(operations) == 1 else []
    expected_names = [argument.get("name") for argument in arguments if isinstance(argument, dict)]
    if contract.get("control_order") != expected_names:
        findings.append("GUI control_order must exactly match model argument order")
    sections = contract.get("sections")
    if not isinstance(sections, list) or not sections:
        findings.append("GUI contract sections must be a nonempty array")
    else:
        flattened: list[str] = []
        section_ids: set[str] = set()
        for section in sections:
            if not isinstance(section, dict):
                findings.append("GUI section must be an object")
                continue
            section_id = section.get("section_id")
            if not isinstance(section_id, str) or not section_id:
                findings.append("GUI section_id must be nonempty")
            elif section_id in section_ids:
                findings.append(f"duplicate GUI section_id: {section_id}")
            else:
                section_ids.add(section_id)
            names = section.get("argument_names")
            if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
                findings.append(f"GUI section {section_id!r} has invalid argument_names")
            else:
                flattened.extend(names)
        if sorted(flattened) != sorted(expected_names) or len(flattened) != len(expected_names):
            findings.append("GUI sections must cover every argument exactly once")
    expected_relationships = model.get("operations", [{}])[0].get("relationships", []) if isinstance(model.get("operations"), list) else []
    if contract.get("relationships") != expected_relationships:
        findings.append("GUI relationships must exactly match capability-model relationships")
    if findings:
        raise VerificationError("GUI-contract validation failed.", details={"findings": findings})
    return {
        "schema_version": 1,
        "status": "PASS",
        "checks": ["argument coverage", "section uniqueness", "control ordering", "relationship parity"],
        "visual_verification_status": "NOT_PERFORMED",
    }
