"""Canonical behavioral claim contracts for PASS 11.

The experimental provider observes.  This module converts repeated observations into
stable claims that can be judged by a separate promotion authority.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Iterable

from adaptive_interface_synthesis.contracts import RuleLifecycle, normalize_rule_lifecycle
from adaptive_interface_synthesis.util import canonical_json_bytes, sha256_bytes


class ReconciliationOutcome(str, Enum):
    AGREEMENT = "AGREEMENT"
    BEHAVIORAL_SUPPLEMENT = "BEHAVIORAL_SUPPLEMENT"
    STATIC_SUPPLEMENT = "STATIC_SUPPLEMENT"
    RESTRICTED_BEHAVIORAL_OVERRIDE = "RESTRICTED_BEHAVIORAL_OVERRIDE"
    UNRESOLVED_CONTRADICTION = "UNRESOLVED_CONTRADICTION"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class EvidenceSource(str, Enum):
    STATIC_VERIFIED = "STATIC_VERIFIED"
    BEHAVIORALLY_VERIFIED = "BEHAVIORALLY_VERIFIED"
    STATIC_AND_BEHAVIORAL_AGREEMENT = "STATIC_AND_BEHAVIORAL_AGREEMENT"
    RESTRICTED_BEHAVIORAL_SUPPORT = "RESTRICTED_BEHAVIORAL_SUPPORT"


@dataclass(frozen=True)
class BehavioralClaim:
    claim_id: str
    target_tree_sha256: str
    target_name: str
    target_version: str
    category: str
    value: dict[str, Any]
    evidence: tuple[str, ...]
    positive_execution_count: int
    negative_probe_count: int
    holdout_execution_count: int
    repeated_discovery_count: int
    deterministic_surface: bool
    contradictions: tuple[str, ...]
    support_boundary: tuple[str, ...]
    confidence: float
    lifecycle: str = RuleLifecycle.CANDIDATE.value
    evidence_source: str = EvidenceSource.RESTRICTED_BEHAVIORAL_SUPPORT.value

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["evidence"] = list(self.evidence)
        payload["contradictions"] = list(self.contradictions)
        payload["support_boundary"] = list(self.support_boundary)
        return payload


def surface_payload(report: dict[str, Any]) -> dict[str, Any]:
    """Return the deterministic part of a behavioral surface."""
    return {
        "provider_id": report.get("provider_id"),
        "identity": report.get("identity", {}).get("launch"),
        "operations": report.get("operations", []),
    }


def surface_fingerprint(report: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json_bytes(surface_payload(report)))


def build_surface_claim(
    *,
    reports: Iterable[dict[str, Any]],
    target_tree_sha256: str,
    target_name: str,
    target_version: str,
    negative_probe_count: int,
    holdout_execution_count: int,
    reconciliation: dict[str, Any],
    support_boundary: Iterable[str],
) -> BehavioralClaim:
    rows = list(reports)
    if not rows:
        raise ValueError("At least one behavioral report is required")
    fingerprints = [surface_fingerprint(row) for row in rows]
    deterministic = len(set(fingerprints)) == 1
    positive = sum(
        1
        for row in rows
        for execution in row.get("safe_executions", [])
        if execution.get("status") == "PASS"
    )
    contradictions = tuple(
        str(item)
        for item in reconciliation.get("disagreements", [])
        if reconciliation.get("status") in {
            ReconciliationOutcome.UNRESOLVED_CONTRADICTION.value,
            "DISAGREEMENT",
        }
    )
    evidence = tuple(
        sorted(
            {
                f"behavioral_report:{surface_fingerprint(row)}"
                for row in rows
            }
            | {
                str(item)
                for row in rows
                for fact in row.get("facts", [])
                for item in fact.get("evidence", [])
            }
        )
    )
    value = surface_payload(rows[0])
    claim_material = {
        "target_tree_sha256": target_tree_sha256,
        "target_name": target_name,
        "target_version": target_version,
        "category": "capability_surface",
        "value": value,
    }
    claim_id = "behavioral-claim-" + sha256_bytes(canonical_json_bytes(claim_material))[:20]
    confidence = 0.0
    confidence += min(len(rows), 3) * 0.15
    confidence += min(positive, 12) * 0.025
    confidence += min(negative_probe_count, 6) * 0.04
    confidence += min(holdout_execution_count, 6) * 0.05
    if deterministic:
        confidence += 0.2
    if contradictions:
        confidence = min(confidence, 0.49)
    return BehavioralClaim(
        claim_id=claim_id,
        target_tree_sha256=target_tree_sha256,
        target_name=target_name,
        target_version=target_version,
        category="capability_surface",
        value=value,
        evidence=evidence,
        positive_execution_count=positive,
        negative_probe_count=negative_probe_count,
        holdout_execution_count=holdout_execution_count,
        repeated_discovery_count=len(rows),
        deterministic_surface=deterministic,
        contradictions=contradictions,
        support_boundary=tuple(support_boundary),
        confidence=round(min(confidence, 1.0), 4),
    )


def validate_behavioral_claim(claim: dict[str, Any], *, require_accepted: bool = False) -> None:
    if not isinstance(claim, dict):
        raise ValueError("Behavioral claim must be an object")
    claim_id = claim.get("claim_id")
    if not isinstance(claim_id, str) or not claim_id.startswith("behavioral-claim-"):
        raise ValueError("Behavioral claim lacks stable claim_id")
    target_hash = claim.get("target_tree_sha256")
    if not isinstance(target_hash, str) or len(target_hash) != 64:
        raise ValueError("Behavioral claim target hash must be SHA-256")
    lifecycle = normalize_rule_lifecycle(str(claim.get("lifecycle", "")))
    if require_accepted and lifecycle is not RuleLifecycle.ACCEPTED:
        raise ValueError("Accepted behavioral claim must use ACCEPTED lifecycle")
    if not isinstance(claim.get("evidence"), list) or not claim["evidence"]:
        raise ValueError("Behavioral claim requires evidence")
    if not isinstance(claim.get("support_boundary"), list) or not claim["support_boundary"]:
        raise ValueError("Behavioral claim requires an explicit support boundary")
    if claim.get("contradictions"):
        raise ValueError("Contradicted behavioral claim cannot be accepted")
    if require_accepted:
        if claim.get("repeated_discovery_count", 0) < 2:
            raise ValueError("Accepted behavioral claim requires repeated discovery")
        if claim.get("positive_execution_count", 0) < 2:
            raise ValueError("Accepted behavioral claim requires repeated positive execution")
        if claim.get("negative_probe_count", 0) < 1:
            raise ValueError("Accepted behavioral claim requires negative probes")
        if claim.get("holdout_execution_count", 0) < 1:
            raise ValueError("Accepted behavioral claim requires holdout execution")
        if claim.get("deterministic_surface") is not True:
            raise ValueError("Accepted behavioral claim requires deterministic surface replay")
