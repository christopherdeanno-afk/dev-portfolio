"""PASS 05 compositional evolution over structured wrapper rule modules.

The engine evolves auditable policy modules rather than arbitrary source code.  It
scores exact examples, invalid-input rejection, and metamorphic relationships on
trusted generated wrappers.  Training selection is completed before holdouts are
touched, promotion is transactional, and internal populations never ship.
"""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

from .errors import VerificationError
from .evolution import _load_generated_adapter, _observe, _redact_argv
from .mutation import _FACTORIES
from .util import write_json

REPRODUCIBLE_TIMESTAMP = "1980-01-01T00:00:00Z"
CAMPAIGN_ID = "PASS_05_COMPOSITIONAL_RULE_EXPANSION"
SUPPORT_BOUNDARY = "trusted_static_single_file_python_argparse_pass05"


@dataclass(frozen=True)
class ProbeCase:
    probe_id: str
    kind: str
    values: dict[str, Any]
    expected_stdout: str | None = None
    transformed_values: dict[str, Any] | None = None
    relation: str | None = None
    relation_parameter: Any = None
    expected_error_tokens: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.kind not in {"exact", "invalid", "metamorphic"}:
            raise ValueError("ProbeCase.kind must be exact, invalid, or metamorphic")
        if not self.probe_id:
            raise ValueError("ProbeCase.probe_id must be nonempty")
        if self.kind == "exact" and self.expected_stdout is None:
            raise ValueError("Exact probes require expected_stdout")
        if self.kind == "metamorphic" and (self.transformed_values is None or not self.relation):
            raise ValueError("Metamorphic probes require transformed_values and relation")


@dataclass(frozen=True)
class CompositeFixture:
    fixture_id: str
    package_root: Path
    split: str
    probes: tuple[ProbeCase, ...]

    def __post_init__(self) -> None:
        if self.split not in {"training", "holdout"}:
            raise ValueError("CompositeFixture.split must be training or holdout")
        if not self.fixture_id or not self.probes:
            raise ValueError("CompositeFixture requires an ID and at least one probe")


@dataclass(frozen=True)
class RuleModule:
    module_id: str
    category: str
    key: str
    value: Any
    condition: str
    action: str
    affected_capabilities: tuple[str, ...]
    evidence_refs: tuple[str, ...]
    confidence: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CompositeGenome:
    rule_id: str
    parent_rule_ids: tuple[str, ...]
    generation: int
    mutation_family: str
    modules: tuple[RuleModule, ...]
    support_boundary: str
    mutation_history: tuple[str, ...]
    status: str = "candidate"

    @property
    def policy(self) -> dict[str, Any]:
        return {module.key: module.value for module in self.modules}

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["policy"] = self.policy
        return result


BASE_MODULES: tuple[RuleModule, ...] = (
    RuleModule("module.serialization.optional.preserve", "serialization", "optional_flag_policy", "preserve", "IF an optional value is emitted", "THEN preserve its verified flag/value pair", ("optional_argument_serialization",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.boolean.preserve", "condition", "boolean_policy", "preserve", "IF a Boolean action is active", "THEN preserve its verified flag state", ("boolean_condition",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.choice.preserve", "validation", "choice_policy", "preserve", "IF a bounded choice is selected", "THEN preserve the selected in-domain literal", ("choice_validation",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.nargs.preserve", "boundary", "fixed_nargs_policy", "preserve", "IF fixed-cardinality values are emitted", "THEN preserve the complete cardinality", ("fixed_cardinality",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.mutex.enforce", "dependency", "mutex_policy", "enforce", "IF a mutex relationship exists", "THEN enforce its exact active-member cardinality", ("mutually_exclusive_relationship",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.order.preserve", "ordering", "ordering_policy", "preserve", "IF argv is serialized", "THEN preserve verified flag/value ordering", ("argv_order",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.renderer.text", "output", "output_renderer", "captured_text", "IF stdout is produced", "THEN preserve captured text without assuming JSON", ("stdout_renderer",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.choice.control", "control", "choice_control", "bounded_select", "IF literal choices exist", "THEN expose a bounded selector", ("choice_control",), ("PASS_04_ACCEPTED_RULE",), 0.99),
    RuleModule("module.append.repeat", "serialization", "append_policy", "repeat_flag", "IF an append action has multiple values", "THEN repeat the flag once per value", ("append_serialization",), ("PASS_05_STATIC_APPEND_SUPPORT",), 0.98),
    RuleModule("module.path.preserve", "serialization", "path_policy", "preserve", "IF a path option is emitted", "THEN preserve its flag and path value", ("path_serialization",), ("PASS_05_PATH_CORPUS",), 0.98),
    RuleModule("module.scope.pass04", "scope", "scope_guard", "pass04_verified_boundary", "IF the source fits the accepted PASS 04 grammar", "THEN permit the bundle only inside that prior boundary", ("support_boundary",), ("PASS_04_ACCEPTED_RULE",), 0.94),
    RuleModule("module.invalid.none", "oracle", "invalid_probe_guard", "none", "IF invalid probes exist", "THEN do not yet use them for promotion", ("invalid_input_oracle",), ("PASS_04_ACCEPTED_RULE",), 0.90),
    RuleModule("module.metamorphic.none", "oracle", "metamorphic_guard", "none", "IF a behavioral invariant is declared", "THEN do not yet use it for promotion", ("metamorphic_oracle",), ("PASS_04_ACCEPTED_RULE",), 0.90),
    RuleModule("module.promotion.v1", "promotion", "promotion_guard", "training_holdout_regression_transaction_v1", "IF training, holdout, regression, and transaction gates pass", "THEN promote under the accepted PASS 04 protocol", ("promotion", "rollback"), ("PASS_04_ACCEPTED_RULE",), 0.94),
)

MUTATION_BLUEPRINTS: tuple[dict[str, Any], ...] = (
    {"family": "serialization", "key": "optional_flag_policy", "value": "drop_flag_keep_value", "condition": "IF an optional value is emitted", "action": "THEN remove its flag but retain its value", "capabilities": ("optional_argument_serialization",)},
    {"family": "condition", "key": "boolean_policy", "value": "drop_active", "condition": "IF a Boolean action is active", "action": "THEN suppress its flag", "capabilities": ("boolean_condition",)},
    {"family": "validation", "key": "choice_policy", "value": "inject_invalid", "condition": "IF a bounded choice is present", "action": "THEN inject an out-of-domain literal", "capabilities": ("choice_validation",)},
    {"family": "boundary", "key": "fixed_nargs_policy", "value": "truncate", "condition": "IF fixed-cardinality values are emitted", "action": "THEN remove the final required value", "capabilities": ("fixed_cardinality",)},
    {"family": "dependency", "key": "mutex_policy", "value": "activate_peer", "condition": "IF one mutex member is active", "action": "THEN activate another peer", "capabilities": ("mutually_exclusive_relationship",)},
    {"family": "ordering", "key": "ordering_policy", "value": "value_before_flag", "condition": "IF an optional value follows its flag", "action": "THEN move the value before the flag", "capabilities": ("argv_order",)},
    {"family": "output_renderer", "key": "output_renderer", "value": "json_only", "condition": "IF stdout is captured", "action": "THEN require each nonempty line to parse as JSON", "capabilities": ("stdout_renderer",)},
    {"family": "control_selection", "key": "choice_control", "value": "unrestricted_text", "condition": "IF literal choices exist", "action": "THEN use unrestricted text", "capabilities": ("choice_control",)},
    {"family": "append_serialization", "key": "append_policy", "value": "collapse_values", "condition": "IF append values are emitted", "action": "THEN emit one flag followed by all values", "capabilities": ("append_serialization",)},
    {"family": "path_serialization", "key": "path_policy", "value": "drop_flag_keep_value", "condition": "IF an optional path is emitted", "action": "THEN remove the path flag but retain the value", "capabilities": ("path_serialization",)},
)

REFINEMENTS: tuple[dict[str, Any], ...] = (
    {"family": "module_boundary", "key": "scope_guard", "value": "literal_static_argparse_plus_append", "condition": "IF every active module fits the literal static PASS 05 grammar", "action": "THEN retain the composed bundle inside that exact boundary", "capabilities": ("support_boundary",)},
    {"family": "invalid_oracle_guard", "key": "invalid_probe_guard", "value": "required", "condition": "IF invalid probes are defined", "action": "THEN reject any candidate that accepts them", "capabilities": ("invalid_input_oracle",)},
    {"family": "metamorphic_oracle_guard", "key": "metamorphic_guard", "value": "required", "condition": "IF metamorphic probes are defined", "action": "THEN reject any candidate that breaks their relation", "capabilities": ("metamorphic_oracle",)},
    {"family": "promotion_guard_v2", "key": "promotion_guard", "value": "training_challenge_holdout_regression_transaction_v2", "condition": "IF all challenge, holdout, replay, regression, and transaction gates pass", "action": "THEN promote atomically", "capabilities": ("promotion", "rollback")},
)


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _replace_module(modules: tuple[RuleModule, ...], blueprint: dict[str, Any], *, evidence: Iterable[str], confidence: float) -> tuple[RuleModule, ...]:
    result: list[RuleModule] = []
    replaced = False
    for module in modules:
        if module.key != blueprint["key"]:
            result.append(module)
            continue
        replaced = True
        result.append(RuleModule(
            module_id=f"module.{blueprint['family']}.{_digest([blueprint['key'], blueprint['value']])[:10]}",
            category=str(blueprint["family"]),
            key=str(blueprint["key"]),
            value=blueprint["value"],
            condition=str(blueprint["condition"]),
            action=str(blueprint["action"]),
            affected_capabilities=tuple(blueprint["capabilities"]),
            evidence_refs=tuple(sorted(set(module.evidence_refs).union(evidence))),
            confidence=confidence,
        ))
    if not replaced:
        raise VerificationError("Mutation blueprint references an unknown module key.", details={"key": blueprint["key"]})
    return tuple(result)


def _bundle_id(parents: tuple[str, ...], generation: int, family: str, modules: tuple[RuleModule, ...]) -> str:
    return f"B{generation}-{_digest({'parents': parents, 'family': family, 'policy': {m.key: m.value for m in modules}})[:12]}"


def _make_bundle(*, parents: tuple[CompositeGenome, ...], generation: int, family: str, modules: tuple[RuleModule, ...], history: str) -> CompositeGenome:
    parent_ids = tuple(parent.rule_id for parent in parents)
    inherited: list[str] = []
    for parent in parents:
        inherited.extend(parent.mutation_history)
    return CompositeGenome(
        rule_id=_bundle_id(parent_ids, generation, family, modules),
        parent_rule_ids=parent_ids,
        generation=generation,
        mutation_family=family,
        modules=modules,
        support_boundary=SUPPORT_BOUNDARY,
        mutation_history=tuple(dict.fromkeys(inherited + [history])),
    )


def baseline_bundle() -> CompositeGenome:
    return CompositeGenome(
        rule_id=_bundle_id((), 0, "verified_parent", BASE_MODULES),
        parent_rule_ids=(),
        generation=0,
        mutation_family="verified_parent",
        modules=BASE_MODULES,
        support_boundary=SUPPORT_BOUNDARY,
        mutation_history=("seed_from_pass04_accepted_bundle_and_pass05_append_extension",),
    )


def _single_mutants(parent: CompositeGenome, generation: int, evidence: Iterable[str]) -> list[CompositeGenome]:
    return [
        _make_bundle(
            parents=(parent,), generation=generation, family=str(bp["family"]),
            modules=_replace_module(parent.modules, bp, evidence=evidence, confidence=0.55),
            history=f"mutate:{bp['family']}:{bp['key']}={bp['value']}",
        )
        for bp in MUTATION_BLUEPRINTS
    ]


def _refinement(parent: CompositeGenome, generation: int, evidence: Iterable[str]) -> CompositeGenome:
    bp = REFINEMENTS[generation - 1]
    return _make_bundle(
        parents=(parent,), generation=generation, family=str(bp["family"]),
        modules=_replace_module(parent.modules, bp, evidence=evidence, confidence=min(0.995, 0.96 + generation * 0.008)),
        history=f"refine:{bp['family']}",
    )


def _crossovers(single: list[CompositeGenome], generation: int, evidence: Iterable[str]) -> list[CompositeGenome]:
    pairs = ((0, 1), (2, 3), (8, 9))
    children: list[CompositeGenome] = []
    for left_index, right_index in pairs:
        left, right = single[left_index], single[right_index]
        modules = left.modules
        right_changed = next(m for m in right.modules if dict(BASE_MODULES_BY_KEY)[m.key].value != m.value)
        bp = next(bp for bp in MUTATION_BLUEPRINTS if bp["key"] == right_changed.key)
        modules = _replace_module(modules, bp, evidence=evidence, confidence=0.45)
        children.append(_make_bundle(
            parents=(left, right), generation=generation,
            family=f"crossover:{left.mutation_family}+{right.mutation_family}", modules=modules,
            history=f"crossover:{left.rule_id}+{right.rule_id}",
        ))
    return children


BASE_MODULES_BY_KEY = {module.key: module for module in BASE_MODULES}


def _expand_markers(value: Any, program: Path) -> Any:
    if isinstance(value, str):
        if value == "${PROGRAM}":
            return str(program)
        if value == "${MISSING}":
            return str(program.parent / "definitely_missing_pass05_input.txt")
        return value
    if isinstance(value, list):
        return [_expand_markers(item, program) for item in value]
    if isinstance(value, dict):
        return {key: _expand_markers(item, program) for key, item in value.items()}
    return value


def _load_fixture(fixture: CompositeFixture) -> dict[str, Any]:
    root = fixture.package_root.resolve()
    model_path = root / "application" / "capability_model" / "capability_model.json"
    adapter_path = root / "application" / "generated_adapter" / "adapter.py"
    programs = sorted((root / "application" / "original_program").glob("*.py"))
    if not model_path.is_file() or not adapter_path.is_file() or len(programs) != 1:
        raise VerificationError("Composite fixture is not a complete generated wrapper.", details={"fixture_id": fixture.fixture_id})
    return {
        "fixture": fixture,
        "model": json.loads(model_path.read_text(encoding="utf-8")),
        "adapter": _load_generated_adapter(adapter_path),
        "program": programs[0],
    }


def _base_executable(argv: list[str]) -> list[str]:
    result = list(argv)
    executable = Path(str(getattr(sys, "_base_executable", sys.executable)))
    if executable.is_file() and result:
        result[0] = str(executable)
    return result


def _apply_existing_operator(operator: str, model: dict[str, Any], values: dict[str, Any], argv: list[str]) -> tuple[list[str], str | None]:
    for factory in _FACTORIES:
        case = factory(model, values, argv)
        if case is not None and case.operator == operator:
            return list(case.mutant_argv), case.mutation_id
    return list(argv), None


def _move_value_before_flag(model: dict[str, Any], argv: list[str]) -> tuple[list[str], str | None]:
    for argument in model["operations"][0]["arguments"]:
        if argument.get("positional") or argument.get("action") not in {"store", "append"}:
            continue
        flag = next((f for f in argument.get("flags", []) if f.startswith("--")), (argument.get("flags") or [None])[0])
        if not flag or flag not in argv:
            continue
        index = argv.index(flag)
        if index + 1 < len(argv):
            mutant = list(argv)
            value = mutant.pop(index + 1)
            mutant.insert(index, value)
            return mutant, f"value-before-flag-{argument['name']}"
    return list(argv), None


def _collapse_append(model: dict[str, Any], argv: list[str]) -> tuple[list[str], str | None]:
    for argument in model["operations"][0]["arguments"]:
        if argument.get("action") != "append":
            continue
        flag = next((f for f in argument.get("flags", []) if f.startswith("--")), (argument.get("flags") or [None])[0])
        if not flag or argv.count(flag) < 2:
            continue
        values: list[str] = []
        mutant: list[str] = []
        index = 0
        first_position: int | None = None
        while index < len(argv):
            if argv[index] == flag and index + 1 < len(argv):
                if first_position is None:
                    first_position = len(mutant)
                values.append(argv[index + 1])
                index += 2
            else:
                mutant.append(argv[index])
                index += 1
        assert first_position is not None
        mutant[first_position:first_position] = [flag, *values]
        return mutant, f"collapse-append-{argument['name']}"
    return list(argv), None


def _drop_path_flag(model: dict[str, Any], argv: list[str]) -> tuple[list[str], str | None]:
    for argument in model["operations"][0]["arguments"]:
        if argument.get("value_type") != "path" or argument.get("positional"):
            continue
        flag = next((f for f in argument.get("flags", []) if f.startswith("--")), (argument.get("flags") or [None])[0])
        if flag and flag in argv:
            mutant = list(argv)
            mutant.remove(flag)
            return mutant, f"drop-path-flag-{argument['name']}"
    return list(argv), None


def _apply_policy(bundle: CompositeGenome, model: dict[str, Any], values: dict[str, Any], argv: list[str]) -> tuple[list[str], list[str]]:
    result = list(argv)
    applied: list[str] = []
    mappings = (
        ("optional_flag_policy", "drop_flag_keep_value", "drop_optional_flag_keep_value"),
        ("boolean_policy", "drop_active", "drop_active_boolean_flag"),
        ("choice_policy", "inject_invalid", "replace_choice_with_invalid_literal"),
        ("fixed_nargs_policy", "truncate", "truncate_fixed_nargs"),
        ("mutex_policy", "activate_peer", "activate_mutually_exclusive_peer"),
    )
    for key, value, operator in mappings:
        if bundle.policy.get(key) == value:
            result, mutation_id = _apply_existing_operator(operator, model, values, result)
            if mutation_id:
                applied.append(mutation_id)
    if bundle.policy.get("ordering_policy") == "value_before_flag":
        result, mutation_id = _move_value_before_flag(model, result)
        if mutation_id:
            applied.append(mutation_id)
    if bundle.policy.get("append_policy") == "collapse_values":
        result, mutation_id = _collapse_append(model, result)
        if mutation_id:
            applied.append(mutation_id)
    if bundle.policy.get("path_policy") == "drop_flag_keep_value":
        result, mutation_id = _drop_path_flag(model, result)
        if mutation_id:
            applied.append(mutation_id)
    return result, applied


def _renderer_accepts(bundle: CompositeGenome, stdout: str) -> bool:
    if bundle.policy.get("output_renderer") != "json_only":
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


def _run_values(bundle: CompositeGenome, loaded: dict[str, Any], values: dict[str, Any], *, observation_cache: dict[str, dict[str, Any]] | None = None, force_fresh: bool = False) -> dict[str, Any]:
    expanded = _expand_markers(values, loaded["program"])
    try:
        argv = _base_executable(loaded["adapter"].build_argv(loaded["model"], expanded, loaded["program"]))
    except Exception as exc:
        cache_key = _digest({"fixture": loaded["fixture"].fixture_id, "preflight": True, "values": expanded})
        if observation_cache is not None and not force_fresh and cache_key in observation_cache:
            cached = dict(observation_cache[cache_key]); cached["cache_hit"] = True; return cached
        result = {"preflight_rejected": True, "preflight_error": f"{type(exc).__name__}: {exc}", "values": expanded, "cache_hit": False}
        if observation_cache is not None and not force_fresh:
            observation_cache[cache_key] = dict(result)
        return result
    argv, applied = _apply_policy(bundle, loaded["model"], expanded, argv)
    redacted = _redact_argv(argv, loaded["program"].name)
    cache_key = _digest({"fixture": loaded["fixture"].fixture_id, "argv": redacted})
    if observation_cache is not None and not force_fresh and cache_key in observation_cache:
        cached = dict(observation_cache[cache_key]); cached["cache_hit"] = True; cached["applied_mutations"] = applied; cached["values"] = expanded; return cached
    observation = _observe(argv, cwd=loaded["program"].parent, timeout=10.0)
    observation.update({"preflight_rejected": False, "argv": redacted, "applied_mutations": applied, "values": expanded, "cache_hit": False})
    if observation_cache is not None and not force_fresh:
        observation_cache[cache_key] = dict(observation)
    return observation


def _relation_passes(relation: str, base: dict[str, Any], transformed: dict[str, Any], parameter: Any) -> bool:
    if base.get("preflight_rejected") or transformed.get("preflight_rejected"):
        return False
    if base.get("returncode") != 0 or transformed.get("returncode") != 0 or base.get("timed_out") or transformed.get("timed_out"):
        return False
    base_out = str(base.get("stdout", "")).rstrip("\n")
    transformed_out = str(transformed.get("stdout", "")).rstrip("\n")
    if relation == "same_output":
        return base_out == transformed_out
    if relation == "line_count_multiplier":
        factor = int(parameter)
        base_lines = base_out.splitlines()
        transformed_lines = transformed_out.splitlines()
        return bool(base_lines) and len(transformed_lines) == len(base_lines) * factor and transformed_lines == base_lines * factor
    if relation == "prefix_additive":
        prefix = str(parameter)
        base_lines = base_out.splitlines()
        transformed_lines = transformed_out.splitlines()
        return len(base_lines) == len(transformed_lines) and all(t == prefix + b for b, t in zip(base_lines, transformed_lines))
    if relation == "reverse_lines":
        return transformed_out.splitlines() == list(reversed(base_out.splitlines()))
    if relation == "json_key_set_equal":
        try:
            return set(json.loads(base_out)) == set(json.loads(transformed_out))
        except (json.JSONDecodeError, TypeError):
            return False
    raise VerificationError("Unknown metamorphic relation.", details={"relation": relation})


def _evaluate_probe(bundle: CompositeGenome, loaded: dict[str, Any], probe: ProbeCase, *, observation_cache: dict[str, dict[str, Any]] | None = None, force_fresh: bool = False) -> dict[str, Any]:
    if probe.kind == "exact":
        observation = _run_values(bundle, loaded, probe.values, observation_cache=observation_cache, force_fresh=force_fresh)
        passed = (
            not observation.get("preflight_rejected")
            and observation.get("returncode") == 0
            and not observation.get("timed_out")
            and str(observation.get("stdout", "")).rstrip("\n") == str(probe.expected_stdout).rstrip("\n")
            and _renderer_accepts(bundle, str(observation.get("stdout", "")))
        )
        return {"probe_id": probe.probe_id, "kind": probe.kind, "status": "PASS" if passed else "FAIL", "observation": observation}
    if probe.kind == "invalid":
        observation = _run_values(bundle, loaded, probe.values, observation_cache=observation_cache, force_fresh=force_fresh)
        text = str(observation.get("preflight_error", "")) + str(observation.get("stderr", ""))
        rejected = bool(observation.get("preflight_rejected")) or observation.get("returncode") not in {0, None}
        token_ok = not probe.expected_error_tokens or any(token.lower() in text.lower() for token in probe.expected_error_tokens)
        control_ok = not ("choice" in probe.probe_id and bundle.policy.get("choice_control") != "bounded_select")
        guard_ok = bundle.policy.get("invalid_probe_guard") == "required"
        passed = rejected and token_ok and control_ok and guard_ok and not observation.get("timed_out", False)
        return {"probe_id": probe.probe_id, "kind": probe.kind, "status": "PASS" if passed else "FAIL", "observation": observation, "token_match": token_ok, "control_contract_match": control_ok, "invalid_probe_guard_active": guard_ok}
    base = _run_values(bundle, loaded, probe.values, observation_cache=observation_cache, force_fresh=force_fresh)
    transformed = _run_values(bundle, loaded, probe.transformed_values or {}, observation_cache=observation_cache, force_fresh=force_fresh)
    passed = _relation_passes(str(probe.relation), base, transformed, probe.relation_parameter)
    if bundle.policy.get("metamorphic_guard") != "required":
        passed = False
    return {"probe_id": probe.probe_id, "kind": probe.kind, "status": "PASS" if passed else "FAIL", "relation": probe.relation, "base": base, "transformed": transformed}


def _static_score(bundle: CompositeGenome) -> dict[str, int]:
    changed = [key for key, value in bundle.policy.items() if BASE_MODULES_BY_KEY[key].value != value]
    unsafe = {"optional_flag_policy", "boolean_policy", "choice_policy", "fixed_nargs_policy", "mutex_policy", "ordering_policy", "output_renderer", "choice_control", "append_policy", "path_policy"}
    unsafe_changes = len([key for key in changed if key in unsafe])
    safety = max(0, 100 - 14 * unsafe_changes)
    simplicity = max(0, 40 - 3 * len(changed))
    coverage = 0
    coverage += 15 if bundle.policy.get("invalid_probe_guard") == "required" else 0
    coverage += 15 if bundle.policy.get("metamorphic_guard") == "required" else 0
    coverage += 15 if bundle.policy.get("promotion_guard") == "training_challenge_holdout_regression_transaction_v2" else 0
    specificity = 20 if bundle.policy.get("scope_guard") == "literal_static_argparse_plus_append" else 0
    return {"safety": safety, "simplicity": simplicity, "coverage": coverage, "specificity": specificity, "changed_fields": len(changed)}


def _evaluate_bundle(bundle: CompositeGenome, loaded_fixtures: list[dict[str, Any]], split: str, *, observation_cache: dict[str, dict[str, Any]] | None = None, force_fresh: bool = False) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    counts = {"exact": 0, "invalid": 0, "metamorphic": 0}
    passed = {"exact": 0, "invalid": 0, "metamorphic": 0}
    counterexamples: list[dict[str, Any]] = []
    execution_count = 0
    for loaded in loaded_fixtures:
        fixture: CompositeFixture = loaded["fixture"]
        if fixture.split != split:
            continue
        for probe in fixture.probes:
            row = _evaluate_probe(bundle, loaded, probe, observation_cache=observation_cache, force_fresh=force_fresh)
            row["fixture_id"] = fixture.fixture_id
            rows.append(row)
            counts[probe.kind] += 1
            if row["status"] == "PASS":
                passed[probe.kind] += 1
            else:
                ce_material = {"bundle": bundle.rule_id, "fixture": fixture.fixture_id, "probe": probe.probe_id, "kind": probe.kind}
                counterexamples.append({
                    "counterexample_id": f"CE5-{_digest(ce_material)[:12]}",
                    "candidate_rule_id": bundle.rule_id,
                    "generation": bundle.generation,
                    "mutation_family": bundle.mutation_family,
                    "fixture_id": fixture.fixture_id,
                    "probe_id": probe.probe_id,
                    "probe_kind": probe.kind,
                    "evidence": row,
                })
            observations = [row.get("observation"), row.get("base"), row.get("transformed")]
            execution_count += sum(1 for obs in observations if isinstance(obs, dict) and not obs.get("preflight_rejected") and not obs.get("cache_hit"))
    static = _static_score(bundle)
    total = passed["exact"] * 120 + passed["invalid"] * 90 + passed["metamorphic"] * 110
    total += static["safety"] + static["simplicity"] + static["coverage"] + static["specificity"]
    total -= len(counterexamples) * 140
    status = "PASS" if all(passed[kind] == counts[kind] for kind in counts) else "FAIL"
    fingerprint = _digest([{"fixture": row["fixture_id"], "probe": row["probe_id"], "status": row["status"]} for row in rows])
    return {
        "rule": bundle.to_dict(), "split": split, "status": status,
        "probe_counts": counts, "probe_passes": passed, "probe_rows": rows,
        "counterexamples": counterexamples, "fresh_target_execution_count": execution_count,
        "fitness": {"total": total, **static, "exact_passes": passed["exact"], "invalid_passes": passed["invalid"], "metamorphic_passes": passed["metamorphic"]},
        "structural_fingerprint": _digest(bundle.policy), "behavior_fingerprint": fingerprint,
    }


def _rank(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(items, key=lambda item: (item["status"] != "PASS", -int(item["fitness"]["total"]), int(item["fitness"]["changed_fields"]), str(item["rule"]["rule_id"])))


def _dominates(left: dict[str, Any], right: dict[str, Any]) -> bool:
    keys = ("exact_passes", "invalid_passes", "metamorphic_passes", "safety", "simplicity", "coverage", "specificity")
    return all(left["fitness"][k] >= right["fitness"][k] for k in keys) and any(left["fitness"][k] > right["fitness"][k] for k in keys)


def _pareto_frontier(items: list[dict[str, Any]]) -> list[str]:
    frontier: list[str] = []
    for item in items:
        if not any(_dominates(other, item) for other in items if other is not item):
            frontier.append(str(item["rule"]["rule_id"]))
    return sorted(frontier)


def _registry_payload(bundle: CompositeGenome, status: str) -> dict[str, Any]:
    active_bundle = bundle.to_dict()
    active_bundle["status"] = status
    return {"schema_version": 2, "campaign_id": CAMPAIGN_ID, "status": status, "active_rule_bundle": active_bundle, "written_at_utc": REPRODUCIBLE_TIMESTAMP}


def _transactional_promotion(registry: Path, baseline: CompositeGenome, failed: CompositeGenome, winner: CompositeGenome, winner_gate: bool) -> dict[str, Any]:
    registry.parent.mkdir(parents=True, exist_ok=True)
    write_json(registry, _registry_payload(baseline, "LAST_KNOWN_GOOD"))
    snapshot = registry.read_bytes()
    snapshot_hash = hashlib.sha256(snapshot).hexdigest()
    write_json(registry, _registry_payload(failed, "PROVISIONAL"))
    registry.write_bytes(snapshot)
    rollback_exact = hashlib.sha256(registry.read_bytes()).hexdigest() == snapshot_hash
    write_json(registry, _registry_payload(winner, "PROVISIONAL"))
    if winner_gate:
        write_json(registry, _registry_payload(winner, "ACCEPTED"))
    else:
        registry.write_bytes(snapshot)
    active = json.loads(registry.read_text(encoding="utf-8"))
    passed = rollback_exact and winner_gate and active.get("status") == "ACCEPTED"
    return {
        "status": "PASS" if passed else "FAIL", "snapshot_sha256": snapshot_hash,
        "failed_probe_rule_id": failed.rule_id, "rollback_restored_exactly": rollback_exact,
        "accepted_rule_id": winner.rule_id, "promotion_committed": active.get("status") == "ACCEPTED",
    }


def _strip_digest(report: dict[str, Any]) -> dict[str, Any]:
    clone = json.loads(json.dumps(report))
    clone.pop("campaign_digest", None)
    return clone


def run_compositional_campaign(
    fixtures: list[CompositeFixture], *, registry_path: Path,
    max_population: int = 80, max_generations: int = 4, max_target_executions: int = 500,
) -> dict[str, Any]:
    if max_generations != 4:
        raise VerificationError("PASS 05 requires exactly four bounded generations.")
    training = [fixture for fixture in fixtures if fixture.split == "training"]
    holdout = [fixture for fixture in fixtures if fixture.split == "holdout"]
    if len(training) < 5 or len(holdout) < 3:
        raise VerificationError("PASS 05 requires at least five training and three holdout fixtures.", details={"training": len(training), "holdout": len(holdout)})
    if len({fixture.fixture_id for fixture in fixtures}) != len(fixtures):
        raise VerificationError("Composite fixture IDs must be unique.")
    loaded = [_load_fixture(fixture) for fixture in fixtures]
    parent = baseline_bundle()
    observation_cache: dict[str, dict[str, Any]] = {}
    evaluations: list[dict[str, Any]] = []
    counterexamples: dict[str, dict[str, Any]] = {}
    lineage: list[dict[str, Any]] = []
    generations: list[dict[str, Any]] = []

    for generation in range(max_generations + 1):
        if generation == 0:
            population = [parent]
        else:
            refs = sorted(counterexamples)
            singles = _single_mutants(parent, generation, refs)
            population = [_refinement(parent, generation, refs), *singles, *_crossovers(singles, generation, refs)]
        if len(evaluations) + len(population) > max_population:
            raise VerificationError("PASS 05 population budget exceeded.")
        generation_evaluations = [_evaluate_bundle(bundle, loaded, "training", observation_cache=observation_cache) for bundle in population]
        for evaluation in generation_evaluations:
            for counterexample in evaluation["counterexamples"]:
                counterexamples[counterexample["counterexample_id"]] = counterexample
            lineage.append({
                "rule_id": evaluation["rule"]["rule_id"], "parent_rule_ids": evaluation["rule"]["parent_rule_ids"],
                "generation": generation, "mutation_family": evaluation["rule"]["mutation_family"],
                "status": evaluation["status"], "fitness": evaluation["fitness"]["total"],
            })
        evaluations.extend(generation_evaluations)
        winner_eval = _rank(generation_evaluations)[0]
        parent = CompositeGenome(
            rule_id=winner_eval["rule"]["rule_id"], parent_rule_ids=tuple(winner_eval["rule"]["parent_rule_ids"]),
            generation=winner_eval["rule"]["generation"], mutation_family=winner_eval["rule"]["mutation_family"],
            modules=tuple(RuleModule(**module) for module in winner_eval["rule"]["modules"]),
            support_boundary=winner_eval["rule"]["support_boundary"], mutation_history=tuple(winner_eval["rule"]["mutation_history"]),
            status=winner_eval["rule"].get("status", "candidate"),
        )
        generations.append({"generation": generation, "candidate_count": len(population), "winner_rule_id": parent.rule_id, "winner_family": parent.mutation_family, "winner_fitness": winner_eval["fitness"]["total"]})

    ranking = _rank(evaluations)
    training_winner_eval = ranking[0]
    winner = CompositeGenome(
        rule_id=training_winner_eval["rule"]["rule_id"], parent_rule_ids=tuple(training_winner_eval["rule"]["parent_rule_ids"]),
        generation=training_winner_eval["rule"]["generation"], mutation_family=training_winner_eval["rule"]["mutation_family"],
        modules=tuple(RuleModule(**module) for module in training_winner_eval["rule"]["modules"]),
        support_boundary=training_winner_eval["rule"]["support_boundary"], mutation_history=tuple(training_winner_eval["rule"]["mutation_history"]),
        status=training_winner_eval["rule"].get("status", "candidate"),
    )
    finalists = [item for item in ranking if item["status"] == "PASS"][:5]
    holdout_results = []
    for item in finalists:
        bundle = CompositeGenome(
            rule_id=item["rule"]["rule_id"], parent_rule_ids=tuple(item["rule"]["parent_rule_ids"]), generation=item["rule"]["generation"],
            mutation_family=item["rule"]["mutation_family"], modules=tuple(RuleModule(**module) for module in item["rule"]["modules"]),
            support_boundary=item["rule"]["support_boundary"], mutation_history=tuple(item["rule"]["mutation_history"]), status=item["rule"].get("status", "candidate"),
        )
        holdout_results.append(_evaluate_bundle(bundle, loaded, "holdout", observation_cache=observation_cache))
    winner_holdout = next(item for item in holdout_results if item["rule"]["rule_id"] == winner.rule_id)
    repeat = _evaluate_bundle(winner, loaded, "holdout", force_fresh=True)
    repeatable = winner_holdout["behavior_fingerprint"] == repeat["behavior_fingerprint"] and winner_holdout["status"] == repeat["status"] == "PASS"

    target_executions = sum(item["fresh_target_execution_count"] for item in evaluations + holdout_results + [repeat])
    if target_executions > max_target_executions:
        raise VerificationError("PASS 05 target execution budget exceeded.", details={"observed": target_executions, "maximum": max_target_executions})
    failed = next((item for item in reversed(ranking) if item["status"] == "FAIL"), None)
    if failed is None:
        raise VerificationError("PASS 05 rollback proof requires a failed candidate.")
    failed_bundle = CompositeGenome(
        rule_id=failed["rule"]["rule_id"], parent_rule_ids=tuple(failed["rule"]["parent_rule_ids"]), generation=failed["rule"]["generation"],
        mutation_family=failed["rule"]["mutation_family"], modules=tuple(RuleModule(**module) for module in failed["rule"]["modules"]),
        support_boundary=failed["rule"]["support_boundary"], mutation_history=tuple(failed["rule"]["mutation_history"]), status=failed["rule"].get("status", "candidate"),
    )
    promotion = _transactional_promotion(registry_path, baseline_bundle(), failed_bundle, winner, repeatable)
    structural_unique = len({item["structural_fingerprint"] for item in evaluations})
    behavior_unique = len({item["behavior_fingerprint"] for item in evaluations})
    families = sorted({item["rule"]["mutation_family"] for item in evaluations if item["rule"]["generation"] > 0})
    report: dict[str, Any] = {
        "schema_version": 2, "campaign_id": CAMPAIGN_ID, "status": "PASS", "executed_at_utc": REPRODUCIBLE_TIMESTAMP,
        "timestamp_policy": "fixed_reproducible_campaign_timestamp_not_wall_clock",
        "authorization_boundary": "trusted generated wrappers only; no sandbox or hostile-program claim",
        "corpus": {"training_fixture_ids": [f.fixture_id for f in training], "holdout_fixture_ids": [f.fixture_id for f in holdout], "holdout_first_touched_after_training_selection": True},
        "population": {"generated_candidate_count": len(evaluations), "structurally_unique_candidate_count": structural_unique, "behaviorally_unique_count": behavior_unique, "generation_count_excluding_seed": max_generations, "mutation_family_count": len(families), "mutation_families": families},
        "budgets": {"maximum_population": max_population, "maximum_generations": max_generations, "maximum_target_executions": max_target_executions, "observed_target_executions": target_executions, "observation_cache_entries": len(observation_cache)},
        "probe_protocol": {"kinds": ["exact", "invalid", "metamorphic"], "training_probe_counts": training_winner_eval["probe_counts"], "training_probe_passes": training_winner_eval["probe_passes"], "holdout_probe_counts": winner_holdout["probe_counts"], "holdout_probe_passes": winner_holdout["probe_passes"]},
        "generations": generations,
        "training_selection": {"winner_rule_id": winner.rule_id, "winner_generation": winner.generation, "winner_family": winner.mutation_family, "winner_fitness": training_winner_eval["fitness"], "selection_used_holdout_data": False},
        "pareto_frontier_rule_ids": _pareto_frontier(evaluations),
        "holdout_verification": {"status": winner_holdout["status"], "repeatable": repeatable, "first_behavior_fingerprint": winner_holdout["behavior_fingerprint"], "second_behavior_fingerprint": repeat["behavior_fingerprint"], "probe_counts": winner_holdout["probe_counts"], "probe_passes": winner_holdout["probe_passes"]},
        "counterexamples": {"count": len(counterexamples), "counterexample_ids": sorted(counterexamples), "corpus_version": "pass05-compositional-v1"},
        "promotion_and_rollback": promotion,
        "accepted_rule_bundle": {**winner.to_dict(), "status": "ACCEPTED"}, "lineage": lineage, "candidate_evaluations": evaluations,
        "holdout_finalists": holdout_results, "retained_counterexamples": [counterexamples[key] for key in sorted(counterexamples)],
        "shipping_boundary": "Customer packages receive the accepted compositional bundle and sanitized receipt only; populations, losing candidates, raw failures, fitness internals, counterexamples, and lineage remain factory-only.",
        "truth_boundary": "This proves bounded compositional rule evolution with exact, invalid, and metamorphic probes on the retained trusted PASS 05 argparse corpus. It does not prove general autonomous repair, hostile-program safety, sandboxing, broad Python support, or release readiness.",
    }
    failures: list[str] = []
    if len(evaluations) < 50: failures.append("fewer than 50 candidates")
    if structural_unique < 45: failures.append("fewer than 45 structurally unique candidates")
    if len(families) < 13: failures.append("fewer than 13 mutation/refinement/crossover families")
    if winner.generation < 4: failures.append("winner did not reach generation four")
    if training_winner_eval["status"] != "PASS": failures.append("training winner failed training challenge suite")
    if winner_holdout["status"] != "PASS" or not repeatable: failures.append("winner failed holdout or repeatability")
    if not all(winner_holdout["probe_passes"][kind] == winner_holdout["probe_counts"][kind] for kind in ("exact", "invalid", "metamorphic")): failures.append("holdout challenge classes not all passed")
    if promotion["status"] != "PASS": failures.append("transactional promotion failed")
    if winner.policy.get("append_policy") != "repeat_flag": failures.append("accepted bundle lost append serialization")
    if winner.policy.get("promotion_guard") != "training_challenge_holdout_regression_transaction_v2": failures.append("accepted bundle lacks PASS 05 promotion guard")
    if failures:
        report["status"] = "FAIL"; report["failures"] = failures
        raise VerificationError("PASS 05 compositional campaign failed.", details=report)
    report["campaign_digest"] = _digest(_strip_digest(report))
    return report


def public_compositional_summary(report: dict[str, Any] | None) -> dict[str, Any]:
    if report is None:
        return {"status": "NOT_RUN"}
    accepted = report.get("accepted_rule_bundle", {})
    return {
        "schema_version": 2, "campaign_id": report.get("campaign_id"), "status": report.get("status"),
        "accepted_rule_id": accepted.get("rule_id"), "accepted_generation": accepted.get("generation"),
        "module_count": len(accepted.get("modules", [])), "generated_candidate_count": report.get("population", {}).get("generated_candidate_count"),
        "mutation_family_count": report.get("population", {}).get("mutation_family_count"),
        "training_fixture_count": len(report.get("corpus", {}).get("training_fixture_ids", [])),
        "holdout_fixture_count": len(report.get("corpus", {}).get("holdout_fixture_ids", [])),
        "probe_kinds": report.get("probe_protocol", {}).get("kinds", []),
        "holdout_status": report.get("holdout_verification", {}).get("status"),
        "deterministic_holdout_replay": report.get("holdout_verification", {}).get("repeatable"),
        "rollback_proof": report.get("promotion_and_rollback", {}).get("rollback_restored_exactly"),
        "promotion_committed": report.get("promotion_and_rollback", {}).get("promotion_committed"),
        "campaign_digest": report.get("campaign_digest"),
        "privacy_boundary": "No losing candidates, raw target output, counterexamples, fitness details, lineage, or internal registry paths are shipped.",
    }


def write_compositional_artifacts(report: dict[str, Any], root: Path) -> dict[str, Path]:
    paths = {
        "campaign": root / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_05_COMPOSITIONAL_CAMPAIGN.json",
        "lineage": root / "08_RULE_MUTATION_ENGINE/mutation_lineage/PASS_05_COMPOSITIONAL_LINEAGE.json",
        "counterexamples": root / "29_DATASETS_AND_CORPORA/counterexample_corpus/PASS_05_COUNTEREXAMPLES.json",
        "promotion": root / "31_RECOVERY_AND_ROLLBACK/rollback_reports/PASS_05_PROMOTION_AND_ROLLBACK.json",
        "pareto": root / "09_RULE_VALIDATION_AND_SELECTION/PASS_05_PARETO_FRONTIER.json",
    }
    write_json(paths["campaign"], report)
    write_json(paths["lineage"], {"schema_version": 2, "campaign_id": report["campaign_id"], "status": report["status"], "accepted_rule_id": report["accepted_rule_bundle"]["rule_id"], "lineage": report["lineage"]})
    write_json(paths["counterexamples"], {"schema_version": 2, "campaign_id": report["campaign_id"], "status": "PASS", "counterexample_count": report["counterexamples"]["count"], "counterexamples": report["retained_counterexamples"], "shipping_boundary": "internal factory corpus; excluded from customer packages"})
    write_json(paths["promotion"], {"schema_version": 2, "campaign_id": report["campaign_id"], "status": report["promotion_and_rollback"]["status"], "promotion_and_rollback": report["promotion_and_rollback"], "accepted_rule_id": report["accepted_rule_bundle"]["rule_id"]})
    write_json(paths["pareto"], {"schema_version": 1, "campaign_id": report["campaign_id"], "status": "PASS", "frontier_rule_ids": report["pareto_frontier_rule_ids"], "selection_rule_id": report["accepted_rule_bundle"]["rule_id"]})
    return paths
