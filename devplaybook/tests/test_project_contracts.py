from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import subprocess
import sys
from string import ascii_lowercase

import pytest

from core.project_contracts import (
    ProjectContractError,
    load_project_contracts,
    project_contracts_from_document,
)
from core.contracts import validate_static_contract_entry
from developer_tools.create_project import create_project


def _entry(
    name: str,
    kind: str,
    *,
    max_positional: int | None = 0,
) -> dict[str, object]:
    return {
        "name": name,
        "kind": kind,
        "min_positional": 0,
        "max_positional": max_positional,
        "allow_varargs": False,
        "allow_varkwargs": False,
        "allow_async": False,
    }


def _manifest() -> dict[str, object]:
    return {
        "schema_version": 1,
        "contracts": {
            "memory_engine": {
                "entries": [
                    _entry("Engine", "class", max_positional=1),
                    _entry("validate", "function"),
                ]
            }
        },
    }


def _run_manager(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "developer_tools/component_manager.py", *args],
        cwd=project,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )


def _available_slots(project: Path, count: int) -> tuple[str, ...]:
    assignments = json.loads(
        (project / "expansion" / "assignments.json").read_text(encoding="utf-8")
    )["assignments"]
    labels = [*ascii_lowercase]
    labels.extend(f"{first}{second}" for first in ascii_lowercase for second in ascii_lowercase)
    available = tuple(
        f"module_{label}"
        for label in labels
        if f"module_{label}" not in assignments
    )
    assert len(available) >= count
    return available[:count]


def test_project_contract_manifest_is_strict_and_structured(tmp_path: Path) -> None:
    path = tmp_path / "contracts.json"
    path.write_text(json.dumps(_manifest()), encoding="utf-8")

    contracts = load_project_contracts(path)

    assert contracts["memory_engine"][0].name == "Engine"
    assert contracts["memory_engine"][0].kind == "class"
    invalid = _manifest()
    invalid["unexpected"] = True
    with pytest.raises(ProjectContractError, match="fields do not match schema"):
        project_contracts_from_document(invalid)


def test_custom_class_and_function_contract_is_transactional(tmp_path: Path) -> None:
    project = create_project(
        tmp_path / "ContractApp",
        project_name="Contract App",
        validate_clone=False,
    )
    compatible_slot, incompatible_slot = _available_slots(project, 2)
    contract_path = project / "config" / "component_contracts.json"
    contract_path.write_text(
        json.dumps(_manifest(), indent=2) + "\n",
        encoding="utf-8",
    )
    compatible = project / "intake" / "compatible_engine.py"
    compatible.write_text(
        "class Engine:\n"
        "    def __init__(self, storage=None):\n"
        "        self.storage = storage\n\n"
        "def validate() -> bool:\n"
        "    return True\n",
        encoding="utf-8",
    )

    accepted = _run_manager(
        project,
        "integrate",
        compatible_slot,
        str(compatible),
        "--id",
        "compatible_engine",
        "--role",
        "engine",
        "--contract",
        "memory_engine",
        "--entry-points",
        "Engine,validate",
        "--no-tests",
    )

    assert accepted.returncode == 0, accepted.stdout + accepted.stderr
    incompatible = project / "intake" / "incompatible_engine.py"
    incompatible.write_text(
        "class Engine:\n"
        "    def __init__(self, required_storage):\n"
        "        self.storage = required_storage\n\n"
        "def validate() -> bool:\n"
        "    return True\n",
        encoding="utf-8",
    )
    target = project / "expansion" / "bays" / f"{incompatible_slot}.py"
    assignments_path = project / "expansion" / "assignments.json"
    before_target = target.read_bytes()
    before_assignments = assignments_path.read_bytes()

    rejected = _run_manager(
        project,
        "integrate",
        incompatible_slot,
        str(incompatible),
        "--id",
        "incompatible_engine",
        "--role",
        "engine",
        "--contract",
        "memory_engine",
        "--entry-points",
        "Engine,validate",
        "--no-tests",
    )

    assert rejected.returncode == 1
    assert (
        f'integration failed; "{incompatible_slot}" was restored to UNASSIGNED'
        in rejected.stderr
    )
    assert target.read_bytes() == before_target
    assert assignments_path.read_bytes() == before_assignments


def test_required_keyword_only_contract_is_checked_statically_and_at_runtime(
    tmp_path: Path,
) -> None:
    manifest = {
        "schema_version": 1,
        "contracts": {
            "statement_ingestor": {
                "entries": [
                    {
                        **_entry("ingest_statement", "function"),
                        "allow_async": True,
                        "required_keyword_only": ["statement_id", "text"],
                    },
                    _entry("validate", "function"),
                ]
            }
        },
    }
    methods = project_contracts_from_document(manifest)["statement_ingestor"]
    tree = ast.parse(
        "async def ingest_statement(*, statement_id, text):\n"
        "    return statement_id, text\n"
    )
    node = tree.body[0]
    assert isinstance(node, ast.AsyncFunctionDef)
    assert validate_static_contract_entry(methods[0], node) is True

    project = create_project(
        tmp_path / "KeywordContractApp",
        project_name="Keyword Contract App",
        validate_clone=False,
    )
    accepted_slot, rejected_slot = _available_slots(project, 2)
    (project / "config" / "component_contracts.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    compatible = project / "intake" / "keyword_ingestor.py"
    compatible.write_text(
        "def validate() -> bool:\n"
        "    return True\n\n"
        "async def ingest_statement(*, statement_id, text):\n"
        "    return statement_id, text\n",
        encoding="utf-8",
    )
    accepted = _run_manager(
        project,
        "integrate",
        accepted_slot,
        str(compatible),
        "--id",
        "keyword_ingestor",
        "--role",
        "ingestion",
        "--contract",
        "statement_ingestor",
        "--entry-points",
        "validate,ingest_statement",
        "--no-tests",
    )
    assert accepted.returncode == 0, accepted.stdout + accepted.stderr

    incompatible = project / "intake" / "wrong_keyword_ingestor.py"
    incompatible.write_text(
        "def validate() -> bool:\n"
        "    return True\n\n"
        "async def ingest_statement(*, statement_id):\n"
        "    return statement_id\n",
        encoding="utf-8",
    )
    target = project / "expansion" / "bays" / f"{rejected_slot}.py"
    assignments_path = project / "expansion" / "assignments.json"
    before_target = target.read_bytes()
    before_assignments = assignments_path.read_bytes()
    rejected = _run_manager(
        project,
        "integrate",
        rejected_slot,
        str(incompatible),
        "--id",
        "wrong_keyword_ingestor",
        "--role",
        "ingestion",
        "--contract",
        "statement_ingestor",
        "--entry-points",
        "validate,ingest_statement",
        "--no-tests",
    )
    assert rejected.returncode == 1
    assert "required keyword-only arguments do not match" in rejected.stderr
    assert target.read_bytes() == before_target
    assert assignments_path.read_bytes() == before_assignments
