"""Authoritative A-ZZ expansion-bay registry."""

from __future__ import annotations

import ast
from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any


EXPANSION_ROOT = Path(__file__).resolve().parent
BAY_ROOT = EXPANSION_ROOT / "bays"
ASSIGNMENTS_PATH = EXPANSION_ROOT / "assignments.json"
SLOT_PATTERN = re.compile(r"^module_(?:[a-z]|[a-z]{2})$")
COMPONENT_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")


class ExpansionRegistryError(RuntimeError):
    """Raised when bay declarations or physical files are invalid."""


@dataclass(frozen=True)
class BayDefinition:
    slot_id: str
    label: str
    component_id: str
    display_name: str
    role: str
    status: str
    module_import: str
    file_path: str
    entry_points: tuple[str, ...]
    depends_on: tuple[str, ...]
    calls: tuple[str, ...]
    resolves: tuple[str, ...]
    replaces: str | None
    replaced_by: str | None
    config_keys: tuple[str, ...]
    contract: str | None
    notes: str
    editable: bool

    @property
    def assigned(self) -> bool:
        return self.status != "UNASSIGNED"

    @property
    def path(self) -> Path:
        return BAY_ROOT / f"{self.slot_id}.py"


def slot_labels() -> tuple[str, ...]:
    letters = tuple(chr(code) for code in range(ord("a"), ord("z") + 1))
    doubles = tuple(first + second for first in letters for second in letters)
    return letters + doubles


def slot_ids() -> tuple[str, ...]:
    return tuple(f"module_{label}" for label in slot_labels())


def load_assignments(path: Path = ASSIGNMENTS_PATH) -> dict[str, dict[str, Any]]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ExpansionRegistryError(f"cannot load expansion assignments: {path}") from exc
    if not isinstance(document, dict) or document.get("schema_version") != 1:
        raise ExpansionRegistryError("expansion assignments require schema_version 1")
    assignments = document.get("assignments")
    if not isinstance(assignments, dict):
        raise ExpansionRegistryError('expansion assignments must contain an "assignments" object')
    result: dict[str, dict[str, Any]] = {}
    for slot_id, raw in assignments.items():
        if slot_id not in slot_ids():
            raise ExpansionRegistryError(f'unknown assigned expansion bay "{slot_id}"')
        if not isinstance(raw, dict):
            raise ExpansionRegistryError(f'assignment for "{slot_id}" must be an object')
        result[slot_id] = dict(raw)
    return result


def get_bays(path: Path = ASSIGNMENTS_PATH) -> tuple[BayDefinition, ...]:
    assignments = load_assignments(path)
    bays = tuple(
        _build_bay(slot_id, assignments.get(slot_id))
        for slot_id in slot_ids()
    )
    component_ids = [bay.component_id for bay in bays]
    duplicates = sorted(
        component_id
        for component_id in set(component_ids)
        if component_ids.count(component_id) > 1
    )
    if duplicates:
        raise ExpansionRegistryError(
            "duplicate component IDs in expansion assignments: " + ", ".join(duplicates)
        )
    return bays


def get_bay(slot_id: str, path: Path = ASSIGNMENTS_PATH) -> BayDefinition:
    normalized = normalize_slot_id(slot_id)
    return next(bay for bay in get_bays(path) if bay.slot_id == normalized)


def get_bay_by_component_id(
    component_id: str,
    path: Path = ASSIGNMENTS_PATH,
) -> BayDefinition:
    for bay in get_bays(path):
        if bay.component_id == component_id:
            return bay
    raise ExpansionRegistryError(
        f'no expansion bay is assigned to component "{component_id}"'
    )


def available_bays(path: Path = ASSIGNMENTS_PATH) -> tuple[BayDefinition, ...]:
    return tuple(bay for bay in get_bays(path) if not bay.assigned)


def normalize_slot_id(value: str) -> str:
    normalized = value.strip().lower()
    if not normalized.startswith("module_"):
        normalized = f"module_{normalized}"
    if not SLOT_PATTERN.fullmatch(normalized) or normalized not in slot_ids():
        raise ExpansionRegistryError(
            f'invalid expansion bay "{value}"; expected module_a through module_zz'
        )
    return normalized


def audit_bays(path: Path = ASSIGNMENTS_PATH) -> bool:
    bays = get_bays(path)
    expected_paths = {bay.path.resolve() for bay in bays}
    actual_paths = {item.resolve() for item in BAY_ROOT.glob("module_*.py")}
    missing = sorted(expected_paths.difference(actual_paths))
    extra = sorted(actual_paths.difference(expected_paths))
    failures: list[str] = []
    if missing:
        failures.append("missing bay files: " + ", ".join(str(item) for item in missing))
    if extra:
        failures.append("unexpected bay files: " + ", ".join(str(item) for item in extra))

    for bay in bays:
        if not bay.path.exists():
            continue
        if bay.path.is_symlink() or not bay.path.is_file():
            failures.append(f"bay is not a regular non-symlink file: {bay.path}")
            continue
        try:
            tree = ast.parse(bay.path.read_text(encoding="utf-8"), filename=str(bay.path))
        except (OSError, UnicodeError, SyntaxError) as exc:
            failures.append(f"bay source cannot be parsed: {bay.path}: {type(exc).__name__}: {exc}")
            continue
        definitions = {
            node.name
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        }
        absent = [name for name in bay.entry_points if name not in definitions]
        if absent:
            failures.append(
                f'{bay.slot_id} ({bay.component_id}) is missing entry points: '
                + ", ".join(absent)
            )

    if failures:
        raise ExpansionRegistryError("expansion bay audit failed\n" + "\n".join(failures))
    return True


def validate() -> bool:
    return audit_bays()


def _build_bay(slot_id: str, assignment: dict[str, Any] | None) -> BayDefinition:
    label = slot_id.removeprefix("module_")
    module_import = f"expansion.bays.{slot_id}"
    file_path = f"expansion/bays/{slot_id}.py"
    if assignment is None:
        return BayDefinition(
            slot_id=slot_id,
            label=label,
            component_id=slot_id,
            display_name=f"Expansion bay {label.upper()}",
            role="expansion",
            status="UNASSIGNED",
            module_import=module_import,
            file_path=file_path,
            entry_points=("validate",),
            depends_on=(),
            calls=(),
            resolves=(),
            replaces=None,
            replaced_by=None,
            config_keys=(),
            contract="expansion",
            notes="Structurally valid expansion bay with no assigned business role.",
            editable=False,
        )

    component_id = _required_string(assignment, "component_id", slot_id)
    if not COMPONENT_ID_PATTERN.fullmatch(component_id):
        raise ExpansionRegistryError(
            f'assignment "{slot_id}" has invalid component_id "{component_id}"'
        )
    status = _required_string(assignment, "status", slot_id)
    if status == "UNASSIGNED":
        raise ExpansionRegistryError(
            f'assignment "{slot_id}" cannot declare status UNASSIGNED'
        )
    return BayDefinition(
        slot_id=slot_id,
        label=label,
        component_id=component_id,
        display_name=str(assignment.get("display_name") or component_id),
        role=_required_string(assignment, "role", slot_id),
        status=status,
        module_import=module_import,
        file_path=file_path,
        entry_points=_string_tuple(assignment, "entry_points", slot_id),
        depends_on=_string_tuple(assignment, "depends_on", slot_id),
        calls=_string_tuple(assignment, "calls", slot_id),
        resolves=_string_tuple(assignment, "resolves", slot_id),
        replaces=_optional_string(assignment, "replaces", slot_id),
        replaced_by=_optional_string(assignment, "replaced_by", slot_id),
        config_keys=_string_tuple(assignment, "config_keys", slot_id),
        contract=_optional_string(assignment, "contract", slot_id),
        notes=str(assignment.get("notes") or ""),
        editable=bool(assignment.get("editable", True)),
    )


def _required_string(data: dict[str, Any], key: str, slot_id: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value:
        raise ExpansionRegistryError(f'assignment "{slot_id}" requires string "{key}"')
    return value


def _optional_string(data: dict[str, Any], key: str, slot_id: str) -> str | None:
    value = data.get(key)
    if value is None:
        return None
    if not isinstance(value, str) or not value:
        raise ExpansionRegistryError(
            f'assignment "{slot_id}" field "{key}" must be null or non-empty string'
        )
    return value


def _string_tuple(data: dict[str, Any], key: str, slot_id: str) -> tuple[str, ...]:
    value = data.get(key, [])
    if not isinstance(value, list) or any(not isinstance(item, str) or not item for item in value):
        raise ExpansionRegistryError(
            f'assignment "{slot_id}" field "{key}" must be a string array'
        )
    if len(set(value)) != len(value):
        raise ExpansionRegistryError(
            f'assignment "{slot_id}" field "{key}" contains duplicates'
        )
    return tuple(value)
