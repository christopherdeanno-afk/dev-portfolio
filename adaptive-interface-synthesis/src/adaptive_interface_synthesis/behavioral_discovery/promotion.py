"""Independent PASS 11 promotion authority for behavioral claims.

The behavioral provider has no direct promotion authority.  This module evaluates
retained evidence, records the legal lifecycle, and commits accepted claims
transactionally only after every bounded gate passes.
"""
from __future__ import annotations

import json
import os
from copy import deepcopy
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from adaptive_interface_synthesis.contracts import RuleLifecycle, validate_rule_transition
from adaptive_interface_synthesis.util import canonical_json_bytes, sha256_bytes

from .claims import ReconciliationOutcome, validate_behavioral_claim


@dataclass(frozen=True)
class BehavioralPromotionPolicy:
    min_repeated_discoveries: int = 2
    min_positive_executions: int = 2
    min_negative_probes: int = 1
    min_holdout_executions: int = 1
    require_deterministic_surface: bool = True
    max_execution_failures: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def evaluate_behavioral_promotion(
    claim: dict[str, Any],
    *,
    reconciliation: dict[str, Any],
    negative_report: dict[str, Any],
    holdout_report: dict[str, Any],
    provider_direct_promotion_authority: bool,
    policy: BehavioralPromotionPolicy | None = None,
) -> dict[str, Any]:
    policy = policy or BehavioralPromotionPolicy()
    failures: list[str] = []
    if provider_direct_promotion_authority:
        failures.append("behavioral provider must not own direct promotion authority")
    outcome = str(reconciliation.get("status"))
    allowed_outcomes = {
        ReconciliationOutcome.AGREEMENT.value,
        ReconciliationOutcome.BEHAVIORAL_SUPPLEMENT.value,
        ReconciliationOutcome.RESTRICTED_BEHAVIORAL_OVERRIDE.value,
    }
    if outcome not in allowed_outcomes:
        failures.append(f"reconciliation outcome blocks promotion: {outcome}")
    if claim.get("repeated_discovery_count", 0) < policy.min_repeated_discoveries:
        failures.append("insufficient repeated discovery")
    if claim.get("positive_execution_count", 0) < policy.min_positive_executions:
        failures.append("insufficient positive executions")
    if negative_report.get("status") != "PASS" or negative_report.get("pass_count", 0) < policy.min_negative_probes:
        failures.append("negative probes did not pass")
    if holdout_report.get("status") != "PASS" or holdout_report.get("pass_count", 0) < policy.min_holdout_executions:
        failures.append("holdout executions did not pass")
    if policy.require_deterministic_surface and claim.get("deterministic_surface") is not True:
        failures.append("behavioral surface did not replay deterministically")
    if claim.get("contradictions"):
        failures.append("claim contains unresolved contradictions")
    lifecycle = [RuleLifecycle.CANDIDATE.value]
    if not failures:
        validate_rule_transition(lifecycle[-1], RuleLifecycle.EXPERIMENTAL)
        lifecycle.append(RuleLifecycle.EXPERIMENTAL.value)
        validate_rule_transition(lifecycle[-1], RuleLifecycle.HOLDOUT_VERIFIED)
        lifecycle.append(RuleLifecycle.HOLDOUT_VERIFIED.value)
        validate_rule_transition(lifecycle[-1], RuleLifecycle.PROVISIONALLY_PROMOTED)
        lifecycle.append(RuleLifecycle.PROVISIONALLY_PROMOTED.value)
        validate_rule_transition(lifecycle[-1], RuleLifecycle.ACCEPTED)
        lifecycle.append(RuleLifecycle.ACCEPTED.value)
    else:
        validate_rule_transition(lifecycle[-1], RuleLifecycle.REJECTED)
        lifecycle.append(RuleLifecycle.REJECTED.value)
    promoted_claim = deepcopy(claim)
    promoted_claim["lifecycle"] = lifecycle[-1]
    if not failures:
        validate_behavioral_claim(promoted_claim, require_accepted=True)
    material = {
        "claim": promoted_claim,
        "reconciliation": reconciliation,
        "negative_report": negative_report,
        "holdout_report": holdout_report,
        "policy": policy.to_dict(),
        "failures": failures,
        "lifecycle": lifecycle,
    }
    return {
        "schema_version": 1,
        "authority_id": "behavioral_promotion_gate_v1",
        "status": "ACCEPTED" if not failures else "REJECTED",
        "failure_count": len(failures),
        "failures": failures,
        "provider_direct_promotion_authority": provider_direct_promotion_authority,
        "policy": policy.to_dict(),
        "lifecycle": lifecycle,
        "claim": promoted_claim,
        "reconciliation": reconciliation,
        "negative_report": negative_report,
        "holdout_report": holdout_report,
        "promotion_digest": sha256_bytes(canonical_json_bytes(material)),
    }


def transactional_commit(registry_path: Path, decision: dict[str, Any]) -> dict[str, Any]:
    registry_path = registry_path.resolve()
    before = registry_path.read_bytes() if registry_path.is_file() else b""
    before_sha256 = sha256_bytes(before)
    if decision.get("status") != "ACCEPTED":
        return {
            "schema_version": 1,
            "status": "ROLLED_BACK",
            "committed": False,
            "registry_path": str(registry_path),
            "before_sha256": before_sha256,
            "after_sha256": before_sha256,
            "reason": "promotion decision was not ACCEPTED",
        }
    payload = {
        "schema_version": 1,
        "status": "ACCEPTED",
        "authority_id": decision["authority_id"],
        "promotion_digest": decision["promotion_digest"],
        "claim": decision["claim"],
    }
    temp = registry_path.with_suffix(registry_path.suffix + ".tmp")
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    temp.write_bytes(canonical_json_bytes(payload))
    os.replace(temp, registry_path)
    after = registry_path.read_bytes()
    return {
        "schema_version": 1,
        "status": "COMMITTED",
        "committed": True,
        "registry_path": str(registry_path),
        "before_sha256": before_sha256,
        "after_sha256": sha256_bytes(after),
        "reason": "independent behavioral promotion gate accepted the claim",
    }
