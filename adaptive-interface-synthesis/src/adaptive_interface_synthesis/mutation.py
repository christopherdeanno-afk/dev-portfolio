"""Bounded multi-operator behavior mutation and evidence-ranked repair campaigns."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from .errors import VerificationError
from .util import base_python_executable, stable_environment, utc_now
from .execution_supervisor import ExecutionPolicy, run_supervised


@dataclass(frozen=True)
class MutationCase:
    operator: str
    mutation_id: str
    argument: str
    mutant_argv: list[str]
    rationale: str


MutationFactory = Callable[[dict[str, Any], dict[str, Any], list[str]], MutationCase | None]


def _redact_argv(argv: list[str], program_name: str) -> list[str]:
    result = list(argv)
    if result:
        result[0] = "<python>"
    if len(result) > 1:
        result[1] = f"application/original_program/{program_name}"
    return result


def _observe(command: list[str], *, cwd: Path, timeout: float = 15.0) -> dict[str, Any]:
    observation = run_supervised(
        command,
        cwd=cwd,
        env=stable_environment(),
        policy=ExecutionPolicy(timeout_seconds=timeout, max_stdout_bytes=8_388_608, max_stderr_bytes=8_388_608),
        workspace_root=cwd,
    )
    return {
        "returncode": observation["returncode"],
        "stdout": observation["stdout"],
        "stderr": observation["stderr"],
        "timed_out": observation["timed_out"],
        "termination": observation["termination"],
    }


def _emission_flag(argument: dict[str, Any]) -> str:
    long_flags = [flag for flag in argument["flags"] if flag.startswith("--")]
    return long_flags[0] if long_flags else argument["flags"][0]


def _active_value(argument: dict[str, Any], values: dict[str, Any]) -> Any:
    return values[argument["name"]] if argument["name"] in values else argument.get("default")


def _missing(value: Any) -> bool:
    return value is None or value == "" or value == []


def _as_items(value: Any) -> list[Any]:
    if isinstance(value, (list, tuple)):
        return list(value)
    if isinstance(value, str) and "," in value:
        return [item.strip() for item in value.split(",") if item.strip()]
    return [value]


def _find_subsequence(haystack: list[str], needle: list[str], *, start: int = 2) -> int | None:
    if not needle:
        return None
    for index in range(start, len(haystack) - len(needle) + 1):
        if haystack[index : index + len(needle)] == needle:
            return index
    return None


def _drop_optional_flag(model: dict[str, Any], values: dict[str, Any], canonical: list[str]) -> MutationCase | None:
    for argument in model["operations"][0]["arguments"]:
        if argument["positional"] or argument["action"] != "store" or argument.get("required"):
            continue
        flag = _emission_flag(argument)
        if flag not in canonical:
            continue
        mutant = list(canonical)
        mutant.remove(flag)
        return MutationCase(
            operator="drop_optional_flag_keep_value",
            mutation_id=f"drop-optional-flag-{argument['name']}",
            argument=argument["name"],
            mutant_argv=mutant,
            rationale="Remove an emitted optional flag while retaining its value.",
        )
    return None


def _replace_choice(model: dict[str, Any], values: dict[str, Any], canonical: list[str]) -> MutationCase | None:
    for argument in model["operations"][0]["arguments"]:
        if not argument.get("choices") or argument["action"] != "store" or argument["positional"]:
            continue
        flag = _emission_flag(argument)
        if flag not in canonical:
            continue
        index = canonical.index(flag) + 1
        if index >= len(canonical):
            continue
        mutant = list(canonical)
        mutant[index] = "__AIS_INVALID_CHOICE__"
        return MutationCase(
            operator="replace_choice_with_invalid_literal",
            mutation_id=f"invalid-choice-{argument['name']}",
            argument=argument["name"],
            mutant_argv=mutant,
            rationale="Replace a verified choice value with an out-of-domain literal.",
        )
    return None


def _drop_boolean(model: dict[str, Any], values: dict[str, Any], canonical: list[str]) -> MutationCase | None:
    for argument in model["operations"][0]["arguments"]:
        if argument["action"] not in {"store_true", "store_false"}:
            continue
        flag = _emission_flag(argument)
        if flag not in canonical:
            continue
        mutant = list(canonical)
        mutant.remove(flag)
        return MutationCase(
            operator="drop_active_boolean_flag",
            mutation_id=f"drop-boolean-{argument['name']}",
            argument=argument["name"],
            mutant_argv=mutant,
            rationale="Remove an active boolean flag and detect semantic output drift.",
        )
    return None


def _decrement_count(model: dict[str, Any], values: dict[str, Any], canonical: list[str]) -> MutationCase | None:
    for argument in model["operations"][0]["arguments"]:
        if argument["action"] != "count":
            continue
        flag = _emission_flag(argument)
        if flag not in canonical:
            continue
        mutant = list(canonical)
        mutant.remove(flag)
        return MutationCase(
            operator="decrement_count_occurrence",
            mutation_id=f"decrement-count-{argument['name']}",
            argument=argument["name"],
            mutant_argv=mutant,
            rationale="Remove one occurrence of a repeated count flag.",
        )
    return None


def _truncate_fixed_nargs(model: dict[str, Any], values: dict[str, Any], canonical: list[str]) -> MutationCase | None:
    for argument in model["operations"][0]["arguments"]:
        nargs = argument.get("nargs")
        if not isinstance(nargs, int) or nargs < 2 or argument["action"] != "store":
            continue
        supplied = _active_value(argument, values)
        if _missing(supplied):
            continue
        items = [str(item) for item in _as_items(supplied)]
        if len(items) != nargs:
            continue
        if argument["positional"]:
            start = _find_subsequence(canonical, items)
        else:
            flag = _emission_flag(argument)
            start = canonical.index(flag) + 1 if flag in canonical else None
        if start is None or start + nargs > len(canonical):
            continue
        mutant = list(canonical)
        del mutant[start + nargs - 1]
        return MutationCase(
            operator="truncate_fixed_nargs",
            mutation_id=f"truncate-fixed-nargs-{argument['name']}",
            argument=argument["name"],
            mutant_argv=mutant,
            rationale="Remove one value from a fixed-cardinality argument.",
        )
    return None


def _omit_required_optional(model: dict[str, Any], values: dict[str, Any], canonical: list[str]) -> MutationCase | None:
    for argument in model["operations"][0]["arguments"]:
        if argument["positional"] or not argument.get("required") or argument["action"] != "store":
            continue
        flag = _emission_flag(argument)
        if flag not in canonical:
            continue
        start = canonical.index(flag)
        remove_count = 1
        nargs = argument.get("nargs")
        if isinstance(nargs, int):
            remove_count += nargs
        else:
            remove_count += 1
        mutant = list(canonical)
        del mutant[start : min(start + remove_count, len(mutant))]
        return MutationCase(
            operator="omit_required_optional",
            mutation_id=f"omit-required-{argument['name']}",
            argument=argument["name"],
            mutant_argv=mutant,
            rationale="Remove a required optional argument and its emitted value.",
        )
    return None


def _synthetic_peer_value(argument: dict[str, Any]) -> list[str]:
    action = argument["action"]
    if action in {"store_true", "store_false", "count"}:
        return []
    choices = argument.get("choices")
    if choices:
        return [str(choices[0])]
    kind = argument.get("value_type")
    if kind == "integer":
        value = "1"
    elif kind == "number":
        value = "1.0"
    elif kind == "path":
        value = "__ais_mutant_nonexistent_path__"
    else:
        value = "ais-mutant-peer"
    nargs = argument.get("nargs")
    count = nargs if isinstance(nargs, int) else 1
    return [value] * count


def _activate_mutex_peer(model: dict[str, Any], values: dict[str, Any], canonical: list[str]) -> MutationCase | None:
    operation = model["operations"][0]
    arguments = {argument["name"]: argument for argument in operation["arguments"]}
    for relationship in operation.get("relationships", []):
        if relationship.get("kind") != "mutually_exclusive":
            continue
        emitted_members = []
        for name in relationship["member_names"]:
            argument = arguments[name]
            flag = _emission_flag(argument)
            if flag in canonical:
                emitted_members.append(name)
        if len(emitted_members) != 1:
            continue
        peer = next((name for name in relationship["member_names"] if name not in emitted_members), None)
        if peer is None:
            continue
        argument = arguments[peer]
        if argument["positional"]:
            continue
        mutant = list(canonical)
        mutant.append(_emission_flag(argument))
        mutant.extend(_synthetic_peer_value(argument))
        return MutationCase(
            operator="activate_mutually_exclusive_peer",
            mutation_id=f"activate-mutex-peer-{relationship['relationship_id']}-{peer}",
            argument=peer,
            mutant_argv=mutant,
            rationale="Activate an additional member of a verified mutually exclusive relationship.",
        )
    return None


_FACTORIES: tuple[MutationFactory, ...] = (
    _drop_optional_flag,
    _replace_choice,
    _drop_boolean,
    _decrement_count,
    _truncate_fixed_nargs,
    _omit_required_optional,
    _activate_mutex_peer,
)


def _repair_candidates(case: MutationCase) -> list[dict[str, Any]]:
    return [
        {
            "strategy": "rebuild_from_verified_capability_model",
            "evidence_tier": "verified",
            "score": 100,
            "selected": True,
            "reason": "The capability model and generated adapter jointly produced the pre-mutation canonical argv.",
        },
        {
            "strategy": "reverse_mutation_from_recorded_lineage",
            "evidence_tier": "observed",
            "score": 70,
            "selected": False,
            "reason": "The mutation lineage identifies the changed token but is weaker than rebuilding from verified source facts.",
        },
        {
            "strategy": "infer_repair_from_target_error_text",
            "evidence_tier": "unverified",
            "score": 20,
            "selected": False,
            "reason": "Target diagnostics may be missing, localized, misleading, or unstable.",
        },
    ]


def _load_generated_adapter(path: Path) -> Any:
    spec = importlib.util.spec_from_file_location("ais_generated_adapter_for_campaign", path)
    if spec is None or spec.loader is None:
        raise VerificationError("Unable to load the generated adapter for mutation campaign.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_mutation_and_repair_campaign(
    package_root: Path,
    *,
    values: dict[str, Any],
    expected_stdout: str | None = None,
) -> dict[str, Any]:
    """Run every applicable bounded mutation operator and reverify evidence-ranked repairs."""
    adapter_path = package_root / "application" / "generated_adapter" / "adapter.py"
    model_path = package_root / "application" / "capability_model" / "capability_model.json"
    program_files = sorted((package_root / "application" / "original_program").glob("*.py"))
    if len(program_files) != 1:
        raise VerificationError("Mutation campaign requires exactly one packaged Python program.")
    program = program_files[0]
    model = json.loads(model_path.read_text(encoding="utf-8"))
    adapter = _load_generated_adapter(adapter_path)
    try:
        canonical_argv = adapter.build_argv(model, values, program)
    except Exception as exc:
        raise VerificationError(
            "Unable to obtain canonical argv from the generated adapter for mutation campaign.",
            details={"error": f"{type(exc).__name__}: {exc}"},
        ) from exc
    if not isinstance(canonical_argv, list) or not all(isinstance(item, str) for item in canonical_argv):
        raise VerificationError("Generated adapter returned an invalid canonical argv.")
    canonical_argv[0] = base_python_executable()

    cases = [case for factory in _FACTORIES if (case := factory(model, values, canonical_argv)) is not None]
    if not cases:
        raise VerificationError(
            "Explicit mutation campaign requested, but no bounded mutation operator applies.",
            details={"available_arguments": [argument["name"] for argument in model["operations"][0]["arguments"]]},
        )

    case_reports: list[dict[str, Any]] = []
    for case in cases:
        mutant = _observe(case.mutant_argv, cwd=program.parent, timeout=10)
        repaired_observation = _observe(canonical_argv, cwd=program.parent, timeout=10)
        repaired = {
            "argv": list(canonical_argv),
            "returncode": repaired_observation["returncode"],
            "stdout": repaired_observation["stdout"],
            "stderr": repaired_observation["stderr"],
            "timed_out": repaired_observation["timed_out"],
        }
        repaired_launcher_returncode = 0 if repaired["returncode"] == 0 and not repaired["timed_out"] else 2

        repaired_stdout = str(repaired.get("stdout", ""))
        repair_passed = (
            repaired_launcher_returncode == 0
            and repaired.get("returncode") == 0
            and repaired.get("timed_out") is False
        )
        if expected_stdout is not None:
            repair_passed = repair_passed and expected_stdout in repaired_stdout

        mutant_disagreed = mutant["timed_out"] or mutant["returncode"] != 0
        if not mutant_disagreed and expected_stdout is not None:
            mutant_disagreed = expected_stdout not in str(mutant["stdout"])
        if not mutant_disagreed:
            mutant_disagreed = (
                mutant["stdout"] != repaired_stdout
                or mutant["stderr"] != str(repaired.get("stderr", ""))
                or mutant["returncode"] != repaired.get("returncode")
            )

        case_status = "REPAIRED_AND_REVERIFIED" if mutant_disagreed and repair_passed else "FAIL"
        case_report = {
            "mutation_id": case.mutation_id,
            "operator": case.operator,
            "argument": case.argument,
            "rationale": case.rationale,
            "status": case_status,
            "mutation": {
                "mutant_argv": _redact_argv(case.mutant_argv, program.name),
                "observed_returncode": mutant["returncode"],
                "observed_stdout": mutant["stdout"],
                "observed_stderr": mutant["stderr"],
                "timed_out": mutant["timed_out"],
                "disagreement_observed": mutant_disagreed,
            },
            "repair_selection": {
                "policy": "highest score wins; verified evidence outranks observed lineage and unverified diagnostics",
                "candidates": _repair_candidates(case),
                "selected_strategy": "rebuild_from_verified_capability_model",
            },
            "repair": {
                "strategy": "rebuild_from_verified_capability_model",
                "repaired_argv": _redact_argv(list(repaired.get("argv", canonical_argv)), program.name),
                "launcher_returncode": repaired_launcher_returncode,
                "target_returncode": repaired.get("returncode"),
                "stdout": repaired_stdout,
                "stderr": repaired.get("stderr", ""),
                "expected_stdout": expected_stdout,
                "reverified": repair_passed,
            },
            "execution_count": 2,
        }
        case_reports.append(case_report)

    failures = [case for case in case_reports if case["status"] != "REPAIRED_AND_REVERIFIED"]
    status = "REPAIRED_AND_REVERIFIED" if not failures else "FAIL"
    representative = case_reports[0]
    report = {
        "schema_version": 2,
        "campaign_id": "PASS_03_MULTI_OPERATOR_EVIDENCE_RANKED_REPAIR",
        "status": status,
        "executed_at_utc": utc_now(),
        "authorization_boundary": "trusted_target; explicit mutation campaign request; no sandbox",
        "canonical_argv": _redact_argv(canonical_argv, program.name),
        "operator_count": len(case_reports),
        "operators": [case["operator"] for case in case_reports],
        "cases": case_reports,
        "candidate_rule": {
            "argument": representative["argument"],
            "canonical_policy": "generated argv is rebuilt from the verified capability model",
        },
        "mutation": {
            "mutation_id": representative["mutation_id"],
            "operator": representative["operator"],
            **representative["mutation"],
        },
        "repair": representative["repair"],
        "execution_count": sum(int(case["execution_count"]) for case in case_reports),
        "all_repairs_reverified": not failures,
        "shipping_boundary": "Raw mutation history is internal factory evidence and is not included in the customer package.",
    }
    if failures:
        raise VerificationError("Multi-operator mutation-and-repair campaign failed.", details=report)
    return report


def public_mutation_summary(report: dict[str, Any] | None) -> dict[str, Any]:
    if report is None:
        return {"status": "NOT_RUN"}
    mutation = report.get("mutation", {})
    repair = report.get("repair", {})
    return {
        "schema_version": 2,
        "campaign_id": report.get("campaign_id"),
        "status": report.get("status"),
        "operator_count": report.get("operator_count", 1),
        "operators": report.get("operators", [mutation.get("operator")]),
        "mutation_id": mutation.get("mutation_id"),
        "operator": mutation.get("operator"),
        "disagreement_observed": all(
            bool(case.get("mutation", {}).get("disagreement_observed")) for case in report.get("cases", [report])
        ),
        "repair_strategy": "rebuild_from_verified_capability_model",
        "repair_reverified": bool(report.get("all_repairs_reverified", repair.get("reverified"))),
        "execution_count": report.get("execution_count"),
        "privacy_boundary": "No raw mutant argv, stdout, stderr, repair candidates, or internal path is shipped.",
    }
