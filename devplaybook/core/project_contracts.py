"""Strict loader for project-owned structural contract definitions."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any


PROJECT_CONTRACTS_PATH = (
    Path(__file__).resolve().parents[1] / "config" / "component_contracts.json"
)
CONTRACT_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
ENTRY_NAME_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
ENTRY_KINDS = frozenset({"function", "class", "callable"})
DOCUMENT_FIELDS = frozenset({"schema_version", "contracts"})
CONTRACT_FIELDS = frozenset({"entries"})
ENTRY_FIELDS = frozenset(
    {
        "name",
        "kind",
        "min_positional",
        "max_positional",
        "allow_varargs",
        "allow_varkwargs",
        "allow_async",
        "required_keyword_only",
    }
)
REQUIRED_ENTRY_FIELDS = ENTRY_FIELDS.difference({"required_keyword_only"})


class ProjectContractError(RuntimeError):
    """Raised when the project contract manifest is missing or invalid."""


@dataclass(frozen=True)
class ContractMethod:
    name: str
    min_positional: int = 0
    max_positional: int | None = 0
    allow_varargs: bool = False
    allow_varkwargs: bool = False
    allow_async: bool = False
    kind: str = "function"
    required_keyword_only: tuple[str, ...] = ()


def load_project_contracts(
    path: Path = PROJECT_CONTRACTS_PATH,
) -> dict[str, tuple[ContractMethod, ...]]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ProjectContractError(
            f"cannot load project contract manifest: {path}"
        ) from exc
    return project_contracts_from_document(document)


def project_contracts_from_document(
    document: object,
) -> dict[str, tuple[ContractMethod, ...]]:
    if not isinstance(document, dict):
        raise ProjectContractError("project contract manifest must be a JSON object")
    _require_exact_fields(document, DOCUMENT_FIELDS, "project contract manifest")
    if document.get("schema_version") != 1:
        raise ProjectContractError(
            "project contract manifest requires schema_version 1"
        )
    raw_contracts = document.get("contracts")
    if not isinstance(raw_contracts, dict):
        raise ProjectContractError('manifest field "contracts" must be an object')

    contracts: dict[str, tuple[ContractMethod, ...]] = {}
    for contract_name, raw_contract in raw_contracts.items():
        if not isinstance(contract_name, str) or not CONTRACT_NAME_PATTERN.fullmatch(
            contract_name
        ):
            raise ProjectContractError(
                f'invalid project contract name "{contract_name}"; use lowercase snake_case'
            )
        if not isinstance(raw_contract, dict):
            raise ProjectContractError(
                f'project contract "{contract_name}" must be an object'
            )
        _require_exact_fields(
            raw_contract,
            CONTRACT_FIELDS,
            f'project contract "{contract_name}"',
        )
        raw_entries = raw_contract.get("entries")
        if not isinstance(raw_entries, list) or not raw_entries:
            raise ProjectContractError(
                f'project contract "{contract_name}" entries must be a non-empty array'
            )
        entries = tuple(
            _parse_entry(contract_name, index, raw_entry)
            for index, raw_entry in enumerate(raw_entries)
        )
        names = [entry.name for entry in entries]
        if len(set(names)) != len(names):
            raise ProjectContractError(
                f'project contract "{contract_name}" has duplicate entry names'
            )
        contracts[contract_name] = entries
    return contracts


def validate() -> bool:
    load_project_contracts()
    return True


def _parse_entry(
    contract_name: str,
    index: int,
    raw_entry: object,
) -> ContractMethod:
    context = f'project contract "{contract_name}" entry {index}'
    if not isinstance(raw_entry, dict):
        raise ProjectContractError(f"{context} must be an object")
    _require_fields(
        raw_entry,
        required=REQUIRED_ENTRY_FIELDS,
        allowed=ENTRY_FIELDS,
        context=context,
    )
    name = raw_entry.get("name")
    if not isinstance(name, str) or not ENTRY_NAME_PATTERN.fullmatch(name):
        raise ProjectContractError(f'{context} has invalid field "name"')
    kind = raw_entry.get("kind")
    if kind not in ENTRY_KINDS:
        raise ProjectContractError(
            f'{context} field "kind" must be function, class, or callable'
        )
    min_positional = _nonnegative_int(raw_entry, "min_positional", context)
    raw_max = raw_entry.get("max_positional")
    if raw_max is None:
        max_positional = None
    else:
        max_positional = _nonnegative_int(raw_entry, "max_positional", context)
        if max_positional < min_positional:
            raise ProjectContractError(
                f'{context} field "max_positional" must be null or at least '
                '"min_positional"'
            )
    allow_varargs = _required_bool(raw_entry, "allow_varargs", context)
    allow_varkwargs = _required_bool(raw_entry, "allow_varkwargs", context)
    allow_async = _required_bool(raw_entry, "allow_async", context)
    if kind == "class" and allow_async:
        raise ProjectContractError(
            f"{context} cannot allow async class construction"
        )
    required_keyword_only = _keyword_only_tuple(
        raw_entry.get("required_keyword_only", []),
        context,
    )
    return ContractMethod(
        name=name,
        min_positional=min_positional,
        max_positional=max_positional,
        allow_varargs=allow_varargs,
        allow_varkwargs=allow_varkwargs,
        allow_async=allow_async,
        kind=kind,
        required_keyword_only=required_keyword_only,
    )


def _require_exact_fields(
    document: dict[str, Any],
    expected: frozenset[str],
    context: str,
) -> None:
    unknown = sorted(set(document).difference(expected))
    missing = sorted(expected.difference(document))
    if unknown or missing:
        raise ProjectContractError(
            f"{context} fields do not match schema; unknown={unknown}, missing={missing}"
        )


def _require_fields(
    document: dict[str, Any],
    *,
    required: frozenset[str],
    allowed: frozenset[str],
    context: str,
) -> None:
    unknown = sorted(set(document).difference(allowed))
    missing = sorted(required.difference(document))
    if unknown or missing:
        raise ProjectContractError(
            f"{context} fields do not match schema; unknown={unknown}, missing={missing}"
        )


def _keyword_only_tuple(value: object, context: str) -> tuple[str, ...]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not ENTRY_NAME_PATTERN.fullmatch(item)
        for item in value
    ):
        raise ProjectContractError(
            f'{context} field "required_keyword_only" must be an array of valid names'
        )
    result = tuple(value)
    if len(set(result)) != len(result):
        raise ProjectContractError(
            f'{context} field "required_keyword_only" contains duplicates'
        )
    return result


def _nonnegative_int(
    document: dict[str, Any],
    field: str,
    context: str,
) -> int:
    value = document.get(field)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ProjectContractError(
            f'{context} field "{field}" must be a non-negative integer'
        )
    return value


def _required_bool(
    document: dict[str, Any],
    field: str,
    context: str,
) -> bool:
    value = document.get(field)
    if not isinstance(value, bool):
        raise ProjectContractError(f'{context} field "{field}" must be boolean')
    return value
