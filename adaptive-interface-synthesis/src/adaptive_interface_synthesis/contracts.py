"""Canonical PASS 09 vocabulary, versions, lifecycle rules, and evidence precedence.

Historical artifacts retain their historical schema and model versions.  New/current
artifacts must use the constants in this module so the implementation has one
machine-readable vocabulary instead of pass-local string literals.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Iterable

CURRENT_PASS_ID = "PASS_12_GUI_VALIDATION"
CURRENT_VERSION = "0.12.0-dev12"
CURRENT_PYPROJECT_VERSION = "0.12.0.dev12"
CURRENT_PROJECT_MODEL_SCHEMA = 9
CURRENT_GUI_SCHEMA = 8
CURRENT_RULE_STORE_SCHEMA = 9
CURRENT_EVIDENCE_SCHEMA = 12
CURRENT_GATE_SCHEMA = 12
CURRENT_PACKAGE_MANIFEST_SCHEMA = 9
CURRENT_SOURCE_EVIDENCE_SCHEMA = 7


class FactStatus(str, Enum):
    OBSERVED = "observed"
    INFERRED = "inferred"
    VERIFIED = "verified"
    CONTRADICTED = "contradicted"
    RESTRICTED = "restricted"
    UNKNOWN = "unknown"


class RuleLifecycle(str, Enum):
    CANDIDATE = "CANDIDATE"
    EXPERIMENTAL = "EXPERIMENTAL"
    HOLDOUT_VERIFIED = "HOLDOUT_VERIFIED"
    PROVISIONALLY_PROMOTED = "PROVISIONALLY_PROMOTED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    ROLLED_BACK = "ROLLED_BACK"
    SUPERSEDED = "SUPERSEDED"


class ArtifactStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    NOT_RUN = "NOT_RUN"
    BLOCKED = "BLOCKED"
    COMPLETE = "COMPLETE"
    INCOMPLETE = "INCOMPLETE"


FACT_PRECEDENCE: tuple[FactStatus, ...] = (
    FactStatus.VERIFIED,
    FactStatus.RESTRICTED,
    FactStatus.OBSERVED,
    FactStatus.INFERRED,
    FactStatus.UNKNOWN,
    FactStatus.CONTRADICTED,
)

# A contradiction never silently loses to another source; it is retained and must be
# resolved explicitly.  The precedence list is used only when no contradiction exists.
EVIDENCE_PRECEDENCE: tuple[str, ...] = (
    "repeated_verified_runtime_observation",
    "verified_integration_assertion",
    "reconciled_runtime_help",
    "bounded_static_observation",
    "bounded_static_inference",
    "unverified_hint",
    "unknown",
)

_ALLOWED_RULE_TRANSITIONS: dict[RuleLifecycle, frozenset[RuleLifecycle]] = {
    RuleLifecycle.CANDIDATE: frozenset({RuleLifecycle.EXPERIMENTAL, RuleLifecycle.REJECTED}),
    RuleLifecycle.EXPERIMENTAL: frozenset({RuleLifecycle.HOLDOUT_VERIFIED, RuleLifecycle.REJECTED}),
    RuleLifecycle.HOLDOUT_VERIFIED: frozenset({RuleLifecycle.PROVISIONALLY_PROMOTED, RuleLifecycle.REJECTED}),
    RuleLifecycle.PROVISIONALLY_PROMOTED: frozenset({RuleLifecycle.ACCEPTED, RuleLifecycle.ROLLED_BACK}),
    RuleLifecycle.ACCEPTED: frozenset({RuleLifecycle.SUPERSEDED, RuleLifecycle.ROLLED_BACK}),
    RuleLifecycle.REJECTED: frozenset(),
    RuleLifecycle.ROLLED_BACK: frozenset({RuleLifecycle.CANDIDATE}),
    RuleLifecycle.SUPERSEDED: frozenset(),
}


@dataclass(frozen=True)
class SchemaIdentity:
    artifact_type: str
    schema_version: int
    model_version: str | None = None
    gui_schema_version: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_type": self.artifact_type,
            "schema_version": self.schema_version,
            "model_version": self.model_version,
            "gui_schema_version": self.gui_schema_version,
        }


def normalize_rule_lifecycle(value: str | RuleLifecycle) -> RuleLifecycle:
    if isinstance(value, RuleLifecycle):
        return value
    try:
        return RuleLifecycle(str(value).upper())
    except ValueError as exc:
        raise ValueError(f"Unknown rule lifecycle state: {value!r}") from exc


def validate_rule_transition(previous: str | RuleLifecycle, following: str | RuleLifecycle) -> None:
    before = normalize_rule_lifecycle(previous)
    after = normalize_rule_lifecycle(following)
    if after not in _ALLOWED_RULE_TRANSITIONS[before]:
        raise ValueError(f"Illegal rule lifecycle transition: {before.value} -> {after.value}")


def validate_accepted_rule_bundle(bundle: dict[str, Any]) -> None:
    """Ensure an accepted bundle is accepted at every authoritative layer."""
    if not isinstance(bundle, dict):
        raise ValueError("Rule bundle must be an object")
    outer = normalize_rule_lifecycle(bundle.get("status", ""))
    if outer is not RuleLifecycle.ACCEPTED:
        raise ValueError("Active rule bundle outer status must be ACCEPTED")
    nested = bundle.get("bundle")
    if nested is not None:
        if not isinstance(nested, dict):
            raise ValueError("Active rule bundle.bundle must be an object")
        inner = normalize_rule_lifecycle(nested.get("status", ""))
        if inner is not RuleLifecycle.ACCEPTED:
            raise ValueError("Active rule bundle nested status must be ACCEPTED")


def validate_fact_records(facts: Iterable[dict[str, Any]]) -> None:
    valid = {item.value for item in FactStatus}
    identifiers: set[str] = set()
    for index, fact in enumerate(facts):
        if not isinstance(fact, dict):
            raise ValueError(f"Fact {index} must be an object")
        fact_id = fact.get("fact_id")
        if not isinstance(fact_id, str) or not fact_id:
            raise ValueError(f"Fact {index} has no stable fact_id")
        if fact_id in identifiers:
            raise ValueError(f"Duplicate fact_id: {fact_id}")
        identifiers.add(fact_id)
        status = fact.get("status")
        if status not in valid:
            raise ValueError(f"Fact {fact_id} uses unknown status {status!r}")
        evidence = fact.get("evidence")
        if not isinstance(evidence, list) or not all(isinstance(item, str) and item for item in evidence):
            raise ValueError(f"Fact {fact_id} evidence must be a list of nonempty strings")


def choose_noncontradicted_fact(records: Iterable[dict[str, Any]]) -> dict[str, Any] | None:
    """Select the strongest fact only when the fact set contains no contradiction."""
    rows = list(records)
    if not rows:
        return None
    if any(row.get("status") == FactStatus.CONTRADICTED.value for row in rows):
        raise ValueError("Contradicted facts require explicit reconciliation")
    ranking = {status.value: index for index, status in enumerate(FACT_PRECEDENCE)}
    return min(rows, key=lambda row: ranking.get(str(row.get("status")), len(ranking)))


def current_schema_catalog() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "pass_id": CURRENT_PASS_ID,
        "version": CURRENT_VERSION,
        "current": {
            "project_capability_model": CURRENT_PROJECT_MODEL_SCHEMA,
            "gui_contract": CURRENT_GUI_SCHEMA,
            "verified_rule_store": CURRENT_RULE_STORE_SCHEMA,
            "verification_evidence": CURRENT_EVIDENCE_SCHEMA,
            "project_gate": CURRENT_GATE_SCHEMA,
            "release_manifest": CURRENT_PACKAGE_MANIFEST_SCHEMA,
            "source_evidence_summary": CURRENT_SOURCE_EVIDENCE_SCHEMA,
        },
        "historical_project_models": [
            {"schema_version": 3, "model_version": "0.6.0-dev6", "gui_schema_version": 2},
            {"schema_version": 4, "model_version": "0.7.0-dev7", "gui_schema_version": 3},
            {"schema_version": 5, "model_version": "0.8.0-dev8", "gui_schema_version": 4},
            {"schema_version": 6, "model_version": "0.9.0-dev9", "gui_schema_version": 5},
            {"schema_version": 7, "model_version": "0.10.0-dev10", "gui_schema_version": 6},
            {"schema_version": 8, "model_version": "0.11.0-dev11", "gui_schema_version": 7},
        ],
        "compatibility_policy": "historical artifacts remain readable; every newly generated project wrapper uses the current tuple",
    }
