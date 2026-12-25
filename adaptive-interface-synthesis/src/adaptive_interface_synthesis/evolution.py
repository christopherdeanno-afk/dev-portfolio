"""Bounded evolutionary search over structured wrapper if/then rule genomes.

PASS 04 deliberately evolves a compact, explicit policy genome rather than arbitrary
Python source.  Candidate behavior is evaluated against trusted generated wrappers,
training data is separated from holdout data, counterexamples are retained, and
promotion is transactional with rollback.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

from .errors import VerificationError
from .mutation import _FACTORIES, _load_generated_adapter, _observe, _redact_argv
from .util import write_json

REPRODUCIBLE_TIMESTAMP = "1980-01-01T00:00:00Z"
CAMPAIGN_ID = "PASS_04_BOUNDED_EVOLUTIONARY_RULE_ENGINE"
SUPPORT_BOUNDARY = "trusted_static_single_file_python_argparse_pass04"


@dataclass(frozen=True)
class EvolutionFixture:
    """One already-generated trusted wrapper used by the evolutionary campaign."""

    fixture_id: str
    package_root: Path
    values: dict[str, Any]
    expected_stdout: str
    split: str

    def __post_init__(self) -> None:
        if self.split not in {"training", "holdout"}:
            raise ValueError("EvolutionFixture.split must be 'training' or 'holdout'")
        if not self.fixture_id:
            raise ValueError("EvolutionFixture.fixture_id must be nonempty")


@dataclass(frozen=True)
class RuleGenome:
    """Machine-readable if/then wrapper policy with lineage and support metadata."""

    rule_id: str
    parent_rule_id: str | None
    generation: int
    mutation_family: str
    condition: str
    action: str
    affected_capabilities: tuple[str, ...]
    policy: dict[str, Any]
    evidence_refs: tuple[str, ...]
    confidence: float
    support_boundary: str
    mutation_history: tuple[str, ...]
    status: str = "candidate"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


BASE_POLICY: dict[str, Any] = {
    "optional_flag_policy": "preserve",
    "boolean_policy": "preserve",
    "choice_policy": "preserve",
    "fixed_nargs_policy": "preserve",
    "mutex_policy": "enforce",
    "ordering_policy": "preserve",
    "output_renderer": "captured_text",
    "choice_control": "bounded_select",
    "scope_guard": "pass03_verified_boundary",
    "counterexample_guard": "none",
    "promotion_guard": "none",
}

# Behavioral changes map to the exact PASS 03 mutation operators where possible.
_POLICY_TO_OPERATOR: tuple[tuple[str, str, str], ...] = (
    ("optional_flag_policy", "drop_flag_keep_value", "drop_optional_flag_keep_value"),
    ("boolean_policy", "drop_active", "drop_active_boolean_flag"),
    ("choice_policy", "inject_invalid", "replace_choice_with_invalid_literal"),
    ("fixed_nargs_policy", "truncate", "truncate_fixed_nargs"),
    ("mutex_policy", "activate_peer", "activate_mutually_exclusive_peer"),
)

# One single mutation from the current generation winner is produced for each item.
_MUTATION_BLUEPRINTS: tuple[dict[str, Any], ...] = (
    {
        "family": "serialization",
        "key": "optional_flag_policy",
        "value": "drop_flag_keep_value",
        "capabilities": ("optional_argument_serialization",),
        "condition": "IF an optional store argument is emitted",
        "action": "THEN remove its flag but retain its value",
    },
    {
        "family": "condition",
        "key": "boolean_policy",
        "value": "drop_active",
        "capabilities": ("boolean_condition",),
        "condition": "IF a boolean action is active",
        "action": "THEN suppress the corresponding flag",
    },
    {
        "family": "validation",
        "key": "choice_policy",
        "value": "inject_invalid",
        "capabilities": ("choice_validation",),
        "condition": "IF a bounded choice argument is present",
        "action": "THEN replace its value with an out-of-domain literal",
    },
    {
        "family": "boundary",
        "key": "fixed_nargs_policy",
        "value": "truncate",
        "capabilities": ("fixed_cardinality",),
        "condition": "IF a fixed-cardinality argument is emitted",
        "action": "THEN remove its final required value",
    },
    {
        "family": "dependency",
        "key": "mutex_policy",
        "value": "activate_peer",
        "capabilities": ("mutually_exclusive_relationship",),
        "condition": "IF exactly one mutex member is active",
        "action": "THEN activate a second peer",
    },
    {
        "family": "ordering",
        "key": "ordering_policy",
        "value": "value_before_flag",
        "capabilities": ("argv_order",),
        "condition": "IF an optional value follows its flag",
        "action": "THEN move the value before the flag",
    },
    {
        "family": "output_renderer",
        "key": "output_renderer",
        "value": "json_only",
        "capabilities": ("stdout_renderer",),
        "condition": "IF stdout is captured",
        "action": "THEN require every nonempty line to parse as JSON",
    },
    {
        "family": "control_selection",
        "key": "choice_control",
        "value": "unrestricted_text",
        "capabilities": ("choice_control",),
        "condition": "IF literal choices exist",
        "action": "THEN render unrestricted text instead of a bounded selector",
    },
)


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _rule_id(parent_rule_id: str | None, generation: int, family: str, policy: dict[str, Any]) -> str:
    material = {"parent": parent_rule_id, "generation": generation, "family": family, "policy": policy}
    return f"R{generation}-{_digest(material)[:12]}"


def _make_rule(
    *,
    parent: RuleGenome | None,
    generation: int,
    family: str,
    condition: str,
    action: str,
    capabilities: tuple[str, ...],
    policy: dict[str, Any],
    evidence_refs: Iterable[str],
    confidence: float,
    history_entry: str,
) -> RuleGenome:
    parent_id = parent.rule_id if parent else None
    history = tuple(parent.mutation_history if parent else ()) + (history_entry,)
    return RuleGenome(
        rule_id=_rule_id(parent_id, generation, family, policy),
        parent_rule_id=parent_id,
        generation=generation,
        mutation_family=family,
        condition=condition,
        action=action,
        affected_capabilities=capabilities,
        policy=dict(policy),
        evidence_refs=tuple(sorted(set(evidence_refs))),
        confidence=confidence,
        support_boundary=SUPPORT_BOUNDARY,
        mutation_history=history,
    )


def baseline_rule() -> RuleGenome:
    return _make_rule(
        parent=None,
        generation=0,
        family="verified_parent",
        condition="IF a trusted static argparse capability model is valid",
        action="THEN preserve the verified PASS 03 serialization, validation, relationship, ordering, control, and renderer policies",
        capabilities=("serialization", "validation", "relationships", "ordering", "controls", "output"),
        policy=BASE_POLICY,
        evidence_refs=("PASS_03_BOUNDED_PRODUCT_GATE",),
        confidence=0.90,
        history_entry="seed_from_pass03_verified_rules",
    )


def _behavior_mutants(parent: RuleGenome, generation: int, counterexample_ids: Iterable[str]) -> list[RuleGenome]:
    result: list[RuleGenome] = []
    refs = tuple(counterexample_ids)
    for blueprint in _MUTATION_BLUEPRINTS:
        policy = dict(parent.policy)
        policy[str(blueprint["key"])] = blueprint["value"]
        result.append(
            _make_rule(
                parent=parent,
                generation=generation,
                family=str(blueprint["family"]),
                condition=str(blueprint["condition"]),
                action=str(blueprint["action"]),
                capabilities=tuple(blueprint["capabilities"]),
                policy=policy,
                evidence_refs=parent.evidence_refs + refs,
                confidence=max(0.10, parent.confidence - 0.20),
                history_entry=f"mutate:{blueprint['family']}:{blueprint['key']}={blueprint['value']}",
            )
        )
    return result


def _refinement(parent: RuleGenome, generation: int, counterexample_ids: Iterable[str]) -> RuleGenome:
    policy = dict(parent.policy)
    if generation == 1:
        family = "scope_refinement"
        policy["scope_guard"] = "literal_static_argparse_only"
        condition = "IF all parser, group, argument, and relationship facts are statically literal"
        action = "THEN allow the verified rule bundle only inside that explicit support boundary"
        capabilities = ("support_boundary",)
        history = "refine:literal_static_argparse_scope"
        confidence = 0.93
    elif generation == 2:
        family = "counterexample_guard"
        policy["counterexample_guard"] = "retained_counterexample_corpus_v1"
        condition = "IF a candidate survives the retained minimal counterexample corpus"
        action = "THEN permit it to remain eligible for holdout evaluation"
        capabilities = ("counterexample_regression",)
        history = "refine:require_retained_counterexamples"
        confidence = 0.96
    else:
        family = "promotion_guard"
        policy["promotion_guard"] = "training_holdout_regression_transaction_v1"
        condition = "IF training, untouched holdout, regression, and transactional promotion gates all pass"
        action = "THEN promote atomically; otherwise restore the last known-good rule set"
        capabilities = ("promotion", "rollback")
        history = "refine:transactional_promotion_and_rollback"
        confidence = 0.99
    return _make_rule(
        parent=parent,
        generation=generation,
        family=family,
        condition=condition,
        action=action,
        capabilities=capabilities,
        policy=policy,
        evidence_refs=parent.evidence_refs + tuple(counterexample_ids),
        confidence=confidence,
        history_entry=history,
    )


def _load_fixture(fixture: EvolutionFixture) -> dict[str, Any]:
    package_root = fixture.package_root.resolve()
    model_path = package_root / "application" / "capability_model" / "capability_model.json"
    adapter_path = package_root / "application" / "generated_adapter" / "adapter.py"
    programs = sorted((package_root / "application" / "original_program").glob("*.py"))
    if not model_path.is_file() or not adapter_path.is_file() or len(programs) != 1:
        raise VerificationError(
            "Evolution fixture is not a complete generated wrapper.",
            details={"fixture_id": fixture.fixture_id, "package_root": str(package_root)},
        )
    model = json.loads(model_path.read_text(encoding="utf-8"))
    adapter = _load_generated_adapter(adapter_path)
    program = programs[0]
    canonical = adapter.build_argv(model, fixture.values, program)
    base_executable = Path(str(getattr(sys, "_base_executable", sys.executable)))
    if base_executable.is_file():
        canonical[0] = str(base_executable)
    return {
        "fixture": fixture,
        "model": model,
        "adapter": adapter,
        "program": program,
        "canonical": canonical,
    }


def _apply_existing_operator(operator: str, model: dict[str, Any], values: dict[str, Any], argv: list[str]) -> tuple[list[str], str | None]:
    for factory in _FACTORIES:
        case = factory(model, values, argv)
        if case is not None and case.operator == operator:
            return list(case.mutant_argv), case.mutation_id
    return list(argv), None


def _move_optional_value_before_flag(model: dict[str, Any], argv: list[str]) -> tuple[list[str], str | None]:
    for argument in model["operations"][0]["arguments"]:
        if argument.get("positional") or argument.get("action") != "store":
            continue
        flags = [flag for flag in argument.get("flags", []) if flag.startswith("--")]
        flag = flags[0] if flags else (argument.get("flags") or [None])[0]
        if not flag or flag not in argv:
            continue
        index = argv.index(flag)
        if index + 1 >= len(argv):
            continue
        mutant = list(argv)
        value = mutant.pop(index + 1)
        mutant.insert(index, value)
        return mutant, f"value-before-flag-{argument['name']}"
    return list(argv), None


def _apply_policy(rule: RuleGenome, loaded: dict[str, Any]) -> tuple[list[str], list[str]]:
    model = loaded["model"]
    values = loaded["fixture"].values
    argv = list(loaded["canonical"])
    applied: list[str] = []
    for key, active_value, operator in _POLICY_TO_OPERATOR:
        if rule.policy.get(key) != active_value:
            continue
        argv, mutation_id = _apply_existing_operator(operator, model, values, argv)
        if mutation_id:
            applied.append(mutation_id)
    if rule.policy.get("ordering_policy") == "value_before_flag":
        argv, mutation_id = _move_optional_value_before_flag(model, argv)
        if mutation_id:
            applied.append(mutation_id)
    return argv, applied


def _stdout_matches(expected: str, observed: str) -> bool:
    return observed.rstrip("\n") == expected.rstrip("\n")


def _renderer_accepts(rule: RuleGenome, stdout: str) -> bool:
    if rule.policy.get("output_renderer") != "json_only":
        return True
    lines = [line for line in stdout.splitlines() if line.strip()]
    if not lines:
        return False
    try:
        for line in lines:
            json.loads(line)
    except json.JSONDecodeError:
        return False
    return True


def _static_score(rule: RuleGenome) -> dict[str, int]:
    changed = [key for key, value in rule.policy.items() if BASE_POLICY.get(key) != value]
    unsafe_keys = {
        "optional_flag_policy",
        "boolean_policy",
        "choice_policy",
        "fixed_nargs_policy",
        "mutex_policy",
        "ordering_policy",
        "output_renderer",
        "choice_control",
    }
    unsafe_changes = sum(1 for key in changed if key in unsafe_keys)
    specificity = 0
    if rule.policy.get("scope_guard") == "literal_static_argparse_only":
        specificity += 12
    if rule.policy.get("counterexample_guard") == "retained_counterexample_corpus_v1":
        specificity += 12
    if rule.policy.get("promotion_guard") == "training_holdout_regression_transaction_v1":
        specificity += 12
    safety = max(0, 40 - (unsafe_changes * 8))
    simplicity = max(0, 20 - (len(changed) * 2))
    return {"specificity": specificity, "safety": safety, "simplicity": simplicity, "changed_fields": len(changed)}


def _token_delta(canonical: list[str], mutant: list[str]) -> dict[str, Any]:
    removed = list(canonical)
    added = list(mutant)
    for token in list(canonical):
        if token in added:
            added.remove(token)
            removed.remove(token)
    return {"removed_tokens": removed, "added_tokens": added, "canonical_length": len(canonical), "mutant_length": len(mutant)}


def _evaluate_rule(
    rule: RuleGenome,
    loaded_fixtures: list[dict[str, Any]],
    split: str,
    *,
    observation_cache: dict[str, dict[str, Any]] | None = None,
    force_fresh: bool = False,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    counterexamples: list[dict[str, Any]] = []
    agreements = 0
    fresh_executions = 0
    cache_hits = 0
    for loaded in loaded_fixtures:
        fixture: EvolutionFixture = loaded["fixture"]
        if fixture.split != split:
            continue
        argv, applied = _apply_policy(rule, loaded)
        cache_material = {
            "fixture_id": fixture.fixture_id,
            "argv": _redact_argv(argv, loaded["program"].name),
            "renderer": rule.policy.get("output_renderer"),
        }
        cache_key = _digest(cache_material)
        if observation_cache is not None and not force_fresh and cache_key in observation_cache:
            observation = dict(observation_cache[cache_key])
            cache_hits += 1
        else:
            observation = _observe(argv, cwd=loaded["program"].parent, timeout=10.0)
            fresh_executions += 1
            if observation_cache is not None and not force_fresh:
                observation_cache[cache_key] = dict(observation)
        stdout_ok = _stdout_matches(fixture.expected_stdout, str(observation["stdout"]))
        renderer_ok = _renderer_accepts(rule, str(observation["stdout"]))
        agreement = observation["returncode"] == 0 and not observation["timed_out"] and stdout_ok and renderer_ok
        if agreement:
            agreements += 1
        row = {
            "fixture_id": fixture.fixture_id,
            "split": split,
            "status": "PASS" if agreement else "FAIL",
            "applied_mutations": applied,
            "argv": _redact_argv(argv, loaded["program"].name),
            "returncode": observation["returncode"],
            "stdout": observation["stdout"],
            "stderr": observation["stderr"],
            "timed_out": observation["timed_out"],
            "stdout_exact_match": stdout_ok,
            "renderer_contract_match": renderer_ok,
        }
        rows.append(row)
        if not agreement:
            material = {
                "candidate": rule.rule_id,
                "fixture": fixture.fixture_id,
                "delta": _token_delta(loaded["canonical"], argv),
                "returncode": observation["returncode"],
                "stdout_ok": stdout_ok,
                "renderer_ok": renderer_ok,
            }
            counterexample_id = f"CE-{_digest(material)[:12]}"
            counterexamples.append(
                {
                    "counterexample_id": counterexample_id,
                    "candidate_rule_id": rule.rule_id,
                    "generation": rule.generation,
                    "mutation_family": rule.mutation_family,
                    "fixture_id": fixture.fixture_id,
                    "split": split,
                    "minimal_token_delta": _token_delta(loaded["canonical"], argv),
                    "mutant_argv": _redact_argv(argv, loaded["program"].name),
                    "expected_stdout": fixture.expected_stdout,
                    "observed_returncode": observation["returncode"],
                    "observed_stdout": observation["stdout"],
                    "observed_stderr": observation["stderr"],
                    "renderer_contract_match": renderer_ok,
                    "truth": "Retained internal counterexample; not customer-shippable evidence.",
                }
            )
    static = _static_score(rule)
    score = agreements * 100 + static["specificity"] + static["safety"] + static["simplicity"]
    behavior_material = [
        {
            "fixture_id": row["fixture_id"],
            "returncode": row["returncode"],
            "stdout": row["stdout"],
            "stderr": row["stderr"],
            "renderer_contract_match": row["renderer_contract_match"],
            "applied_mutations": row["applied_mutations"],
        }
        for row in rows
    ]
    return {
        "rule": rule.to_dict(),
        "split": split,
        "status": "PASS" if rows and agreements == len(rows) else "FAIL",
        "agreement_count": agreements,
        "fixture_count": len(rows),
        "fresh_execution_count": fresh_executions,
        "cache_hit_count": cache_hits,
        "fitness": {
            "total": score,
            "behavioral_correctness": agreements * 100,
            "specificity": static["specificity"],
            "safety": static["safety"],
            "simplicity": static["simplicity"],
            "changed_policy_fields": static["changed_fields"],
            "weights_version": "pass04-explicit-v1",
        },
        "structural_fingerprint": _digest(rule.to_dict()),
        "behavior_fingerprint": _digest(behavior_material),
        "fixture_results": rows,
        "counterexamples": counterexamples,
    }


def _rank(evaluations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        evaluations,
        key=lambda item: (
            -int(item["fitness"]["total"]),
            0 if item["status"] == "PASS" else 1,
            -float(item["rule"]["confidence"]),
            item["rule"]["rule_id"],
        ),
    )


def _deduplicate(evaluations: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    retained: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    structural_seen: dict[str, dict[str, Any]] = {}
    behavior_seen: dict[str, dict[str, Any]] = {}
    for evaluation in _rank(evaluations):
        structural = evaluation["structural_fingerprint"]
        behavior = evaluation["behavior_fingerprint"]
        if structural in structural_seen:
            rejected.append({"rule_id": evaluation["rule"]["rule_id"], "reason": "duplicate_structure", "winner": structural_seen[structural]["rule"]["rule_id"]})
            continue
        structural_seen[structural] = evaluation
        if behavior in behavior_seen:
            winner = behavior_seen[behavior]
            rejected.append({"rule_id": evaluation["rule"]["rule_id"], "reason": "behavioral_duplicate_dominated", "winner": winner["rule"]["rule_id"]})
            continue
        behavior_seen[behavior] = evaluation
        retained.append(evaluation)
    return retained, rejected


def _registry_payload(rule: RuleGenome, *, status: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "campaign_id": CAMPAIGN_ID,
        "status": status,
        "active_rule": rule.to_dict(),
        "written_at_utc": REPRODUCIBLE_TIMESTAMP,
    }


def _transactional_promotion(
    registry_path: Path,
    *,
    baseline: RuleGenome,
    failed_candidate: RuleGenome,
    failed_gate_passed: bool,
    winner: RuleGenome,
    winner_gate_passed: bool,
) -> dict[str, Any]:
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(registry_path, _registry_payload(baseline, status="LAST_KNOWN_GOOD"))
    snapshot = registry_path.read_bytes()
    snapshot_sha256 = hashlib.sha256(snapshot).hexdigest()

    write_json(registry_path, _registry_payload(failed_candidate, status="PROVISIONAL"))
    rollback_performed = False
    if not failed_gate_passed:
        registry_path.write_bytes(snapshot)
        rollback_performed = True
    rollback_restored = hashlib.sha256(registry_path.read_bytes()).hexdigest() == snapshot_sha256

    write_json(registry_path, _registry_payload(winner, status="PROVISIONAL"))
    committed = False
    if winner_gate_passed:
        write_json(registry_path, _registry_payload(winner, status="ACCEPTED"))
        committed = True
    else:
        registry_path.write_bytes(snapshot)

    active = json.loads(registry_path.read_text(encoding="utf-8"))
    return {
        "schema_version": 1,
        "status": "PASS" if rollback_performed and rollback_restored and committed else "FAIL",
        "snapshot_sha256": snapshot_sha256,
        "failed_promotion_probe": {
            "candidate_rule_id": failed_candidate.rule_id,
            "gate_passed": failed_gate_passed,
            "rollback_performed": rollback_performed,
            "snapshot_restored_exactly": rollback_restored,
        },
        "accepted_promotion": {
            "candidate_rule_id": winner.rule_id,
            "gate_passed": winner_gate_passed,
            "committed": committed,
        },
        "active_registry_status": active.get("status"),
        "active_rule_id": active.get("active_rule", {}).get("rule_id"),
    }


def _strip_volatile(report: dict[str, Any]) -> dict[str, Any]:
    clone = json.loads(json.dumps(report))
    clone.pop("campaign_digest", None)
    return clone


def run_evolution_campaign(
    fixtures: list[EvolutionFixture],
    *,
    registry_path: Path,
    max_population: int = 40,
    max_generations: int = 3,
    max_target_executions: int = 200,
) -> dict[str, Any]:
    """Run a deterministic three-generation bounded rule evolution campaign."""
    if max_generations != 3:
        raise VerificationError("PASS 04 requires exactly three bounded mutation generations.")
    training = [fixture for fixture in fixtures if fixture.split == "training"]
    holdout = [fixture for fixture in fixtures if fixture.split == "holdout"]
    if len(training) < 3 or len(holdout) < 2:
        raise VerificationError(
            "PASS 04 requires at least three training fixtures and two untouched holdout fixtures.",
            details={"training": len(training), "holdout": len(holdout)},
        )
    fixture_ids = [fixture.fixture_id for fixture in fixtures]
    if len(fixture_ids) != len(set(fixture_ids)):
        raise VerificationError("Evolution fixture IDs must be unique.")

    loaded = [_load_fixture(fixture) for fixture in fixtures]
    all_evaluations: list[dict[str, Any]] = []
    observation_cache: dict[str, dict[str, Any]] = {}
    lineage: list[dict[str, Any]] = []
    counterexamples: dict[str, dict[str, Any]] = {}
    generation_reports: list[dict[str, Any]] = []
    parent = baseline_rule()

    for generation in range(0, max_generations + 1):
        if generation == 0:
            population = [parent]
        else:
            refs = sorted(counterexamples)
            population = [_refinement(parent, generation, refs)] + _behavior_mutants(parent, generation, refs)
        if len(all_evaluations) + len(population) > max_population:
            raise VerificationError("Evolution population budget exceeded.")
        evaluations = [_evaluate_rule(rule, loaded, "training", observation_cache=observation_cache) for rule in population]
        for evaluation in evaluations:
            for counterexample in evaluation["counterexamples"]:
                counterexamples[counterexample["counterexample_id"]] = counterexample
            lineage.append(
                {
                    "rule_id": evaluation["rule"]["rule_id"],
                    "parent_rule_id": evaluation["rule"]["parent_rule_id"],
                    "generation": evaluation["rule"]["generation"],
                    "mutation_family": evaluation["rule"]["mutation_family"],
                    "status": evaluation["status"],
                    "fitness": evaluation["fitness"]["total"],
                }
            )
        all_evaluations.extend(evaluations)
        ranked = _rank(evaluations)
        winner_eval = ranked[0]
        parent = RuleGenome(**winner_eval["rule"])
        generation_reports.append(
            {
                "generation": generation,
                "candidate_count": len(population),
                "winner_rule_id": parent.rule_id,
                "winner_family": parent.mutation_family,
                "winner_fitness": winner_eval["fitness"]["total"],
                "winner_training_status": winner_eval["status"],
            }
        )

    structural_unique = len({evaluation["structural_fingerprint"] for evaluation in all_evaluations})
    retained_unique, duplicate_rejections = _deduplicate(all_evaluations)
    ranking = _rank(all_evaluations)
    training_winner_eval = ranking[0]
    training_winner = RuleGenome(**training_winner_eval["rule"])

    # The holdout set is first touched only after the training ranking is complete.
    finalist_training = [item for item in ranking if item["status"] == "PASS"][:3]
    finalist_holdout: list[dict[str, Any]] = []
    for item in finalist_training:
        rule = RuleGenome(**item["rule"])
        holdout_eval = _evaluate_rule(rule, loaded, "holdout", observation_cache=observation_cache)
        finalist_holdout.append(holdout_eval)
        for counterexample in holdout_eval["counterexamples"]:
            counterexamples[counterexample["counterexample_id"]] = counterexample
    winner_holdout = next((item for item in finalist_holdout if item["rule"]["rule_id"] == training_winner.rule_id), None)
    if winner_holdout is None:
        raise VerificationError("Training winner was not included in holdout evaluation.")

    # Repeat the winner on holdout to verify deterministic observations.
    winner_holdout_repeat = _evaluate_rule(training_winner, loaded, "holdout", force_fresh=True)
    repeatable = (
        winner_holdout["behavior_fingerprint"] == winner_holdout_repeat["behavior_fingerprint"]
        and winner_holdout["status"] == "PASS"
        and winner_holdout_repeat["status"] == "PASS"
    )

    execution_count = sum(item["fresh_execution_count"] for item in all_evaluations)
    execution_count += sum(item["fresh_execution_count"] for item in finalist_holdout)
    execution_count += winner_holdout_repeat["fresh_execution_count"]
    if execution_count > max_target_executions:
        raise VerificationError(
            "Evolution target execution budget exceeded.",
            details={"observed": execution_count, "maximum": max_target_executions},
        )

    failed_candidates = [item for item in ranking if item["status"] != "PASS"]
    if not failed_candidates:
        raise VerificationError("PASS 04 rollback proof requires at least one failed candidate.")
    failed_probe = RuleGenome(**failed_candidates[-1]["rule"])
    all_fixture_winner = _evaluate_rule(training_winner, loaded, "training", observation_cache=observation_cache)["status"] == "PASS" and winner_holdout["status"] == "PASS"
    promotion = _transactional_promotion(
        registry_path,
        baseline=baseline_rule(),
        failed_candidate=failed_probe,
        failed_gate_passed=False,
        winner=training_winner,
        winner_gate_passed=all_fixture_winner and repeatable,
    )

    mutation_families = sorted({item["rule"]["mutation_family"] for item in all_evaluations if item["rule"]["generation"] > 0})
    report: dict[str, Any] = {
        "schema_version": 1,
        "campaign_id": CAMPAIGN_ID,
        "status": "PASS",
        "executed_at_utc": REPRODUCIBLE_TIMESTAMP,
        "timestamp_policy": "fixed_reproducible_campaign_timestamp_not_wall_clock",
        "authorization_boundary": "trusted generated wrappers only; no sandbox; no hostile-program claim",
        "budgets": {
            "maximum_population": max_population,
            "maximum_generations": max_generations,
            "maximum_target_executions": max_target_executions,
            "observed_target_executions": execution_count,
            "observation_cache_entries": len(observation_cache),
            "candidate_fixture_evaluations": sum(item["fixture_count"] for item in all_evaluations) + sum(item["fixture_count"] for item in finalist_holdout) + winner_holdout_repeat["fixture_count"],
        },
        "corpus": {
            "training_fixture_ids": [fixture.fixture_id for fixture in training],
            "holdout_fixture_ids": [fixture.fixture_id for fixture in holdout],
            "holdout_first_touched_after_training_selection": True,
        },
        "population": {
            "generated_candidate_count": len(all_evaluations),
            "structurally_unique_candidate_count": structural_unique,
            "behaviorally_unique_retained_count": len(retained_unique),
            "duplicate_rejection_count": len(duplicate_rejections),
            "mutation_family_count": len(mutation_families),
            "mutation_families": mutation_families,
            "generation_count_excluding_seed": max_generations,
        },
        "generations": generation_reports,
        "training_selection": {
            "winner_rule_id": training_winner.rule_id,
            "winner_generation": training_winner.generation,
            "winner_family": training_winner.mutation_family,
            "winner_fitness": training_winner_eval["fitness"],
            "selection_used_holdout_data": False,
        },
        "holdout_verification": {
            "status": winner_holdout["status"],
            "fixture_count": winner_holdout["fixture_count"],
            "agreement_count": winner_holdout["agreement_count"],
            "repeatable": repeatable,
            "first_run_behavior_fingerprint": winner_holdout["behavior_fingerprint"],
            "second_run_behavior_fingerprint": winner_holdout_repeat["behavior_fingerprint"],
        },
        "counterexamples": {
            "count": len(counterexamples),
            "counterexample_ids": sorted(counterexamples),
            "corpus_version": "pass04-retained-v1",
        },
        "deduplication": {
            "policy": "canonical structure first; behavior fingerprints retain only the highest-ranked representative",
            "rejections": duplicate_rejections,
        },
        "promotion_and_rollback": promotion,
        "accepted_rule": training_winner.to_dict(),
        "lineage": lineage,
        "candidate_evaluations": all_evaluations,
        "holdout_finalists": finalist_holdout,
        "retained_counterexamples": [counterexamples[key] for key in sorted(counterexamples)],
        "shipping_boundary": "Customer packages receive only the accepted verified rule bundle and a sanitized campaign receipt; populations, losing candidates, raw target failures, fitness internals, counterexamples, and lineage remain factory-only.",
        "truth_boundary": "This proves bounded structured rule evolution for the retained trusted static argparse corpus. It does not prove general autonomous repair, arbitrary GUI evolution, hostile-program safety, sandboxing, broad Python support, or release readiness.",
    }

    failures: list[str] = []
    if report["population"]["generated_candidate_count"] < 20:
        failures.append("fewer than 20 candidates generated")
    if report["population"]["structurally_unique_candidate_count"] < 20:
        failures.append("fewer than 20 structurally unique candidates")
    if report["population"]["mutation_family_count"] < 5:
        failures.append("fewer than five mutation families")
    if report["population"]["generation_count_excluding_seed"] < 3:
        failures.append("fewer than three generations")
    if winner_holdout["status"] != "PASS" or not repeatable:
        failures.append("training winner failed holdout or repeatability")
    if promotion["status"] != "PASS":
        failures.append("transactional promotion/rollback failed")
    if training_winner.policy.get("promotion_guard") != "training_holdout_regression_transaction_v1":
        failures.append("accepted rule lacks final promotion guard")
    if failures:
        report["status"] = "FAIL"
        report["failures"] = failures
        raise VerificationError("PASS 04 evolutionary rule campaign failed.", details=report)

    report["campaign_digest"] = _digest(_strip_volatile(report))
    return report


def public_evolution_summary(report: dict[str, Any] | None) -> dict[str, Any]:
    """Return the customer-safe PASS 04 receipt."""
    if report is None:
        return {"status": "NOT_RUN"}
    population = report.get("population", {})
    holdout = report.get("holdout_verification", {})
    promotion = report.get("promotion_and_rollback", {})
    accepted = report.get("accepted_rule", {})
    return {
        "schema_version": 1,
        "campaign_id": report.get("campaign_id"),
        "status": report.get("status"),
        "accepted_rule_id": accepted.get("rule_id"),
        "accepted_rule_generation": accepted.get("generation"),
        "generated_candidate_count": population.get("generated_candidate_count"),
        "mutation_family_count": population.get("mutation_family_count"),
        "training_fixture_count": len(report.get("corpus", {}).get("training_fixture_ids", [])),
        "holdout_fixture_count": holdout.get("fixture_count"),
        "holdout_status": holdout.get("status"),
        "deterministic_holdout_replay": holdout.get("repeatable"),
        "rollback_proof": promotion.get("failed_promotion_probe", {}).get("snapshot_restored_exactly"),
        "promotion_committed": promotion.get("accepted_promotion", {}).get("committed"),
        "campaign_digest": report.get("campaign_digest"),
        "privacy_boundary": "No losing candidates, raw target output, counterexamples, fitness details, lineage, registry paths, or internal factory evidence is shipped.",
    }


def write_campaign_artifacts(report: dict[str, Any], root: Path) -> dict[str, Path]:
    """Write the internal PASS 04 evidence split into zero-context artifacts."""
    audit = root / "23_EVIDENCE_AND_AUDIT" / "audit_reports"
    lineage_dir = root / "08_RULE_MUTATION_ENGINE" / "mutation_lineage"
    counterexample_dir = root / "29_DATASETS_AND_CORPORA" / "counterexample_corpus"
    promotion_dir = root / "31_RECOVERY_AND_ROLLBACK" / "rollback_reports"
    paths = {
        "campaign": audit / "PASS_04_EVOLUTION_CAMPAIGN.json",
        "lineage": lineage_dir / "PASS_04_RULE_LINEAGE.json",
        "counterexamples": counterexample_dir / "PASS_04_COUNTEREXAMPLES.json",
        "promotion": promotion_dir / "PASS_04_PROMOTION_AND_ROLLBACK.json",
    }
    write_json(paths["campaign"], report)
    write_json(
        paths["lineage"],
        {
            "schema_version": 1,
            "campaign_id": report["campaign_id"],
            "status": report["status"],
            "lineage": report["lineage"],
            "accepted_rule_id": report["accepted_rule"]["rule_id"],
        },
    )
    write_json(
        paths["counterexamples"],
        {
            "schema_version": 1,
            "campaign_id": report["campaign_id"],
            "status": "PASS",
            "counterexample_count": report["counterexamples"]["count"],
            "counterexamples": report["retained_counterexamples"],
            "shipping_boundary": "internal factory corpus; excluded from customer packages",
        },
    )
    write_json(
        paths["promotion"],
        {
            "schema_version": 1,
            "campaign_id": report["campaign_id"],
            "status": report["promotion_and_rollback"]["status"],
            "promotion_and_rollback": report["promotion_and_rollback"],
            "accepted_rule_id": report["accepted_rule"]["rule_id"],
        },
    )
    return paths
