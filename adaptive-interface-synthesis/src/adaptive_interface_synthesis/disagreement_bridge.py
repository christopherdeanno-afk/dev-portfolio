"""Structured bridge from real-ingestion failures into future autonomous repair lanes.

PASS 09 deliberately does not auto-promote repairs from these records.  It makes the
junction explicit and machine-readable so a supplementary engine can consume the same
counterexample contract later without package-specific patches in the core pipeline.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .contracts import CURRENT_PASS_ID
from .util import utc_now, write_json


def _stable_id(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "real-ingestion-" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def classify_failure(error: Exception) -> str:
    text = str(error).lower()
    if "nested subcommand" in text:
        return "hierarchical_command_model"
    if "choices must resolve" in text or "static data" in text:
        return "bounded_static_expression_resolution"
    if "argumentparser" in text and "reachable" in text:
        return "parser_acquisition"
    if "multiple" in text and "entry point" in text:
        return "entry_point_selection"
    if "custom action" in text or "unsupported action" in text:
        return "argument_action_extension"
    return "unclassified_discovery_or_verification_gap"


def record_disagreement(
    root: Path,
    *,
    job_id: str,
    source_name: str,
    source_tree_sha256: str,
    stage: str,
    error: Exception,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    basis = {
        "job_id": job_id,
        "source_name": source_name,
        "source_tree_sha256": source_tree_sha256,
        "stage": stage,
        "error_type": type(error).__name__,
        "error": str(error),
        "details": details or {},
    }
    record = {
        "schema_version": 1,
        "counterexample_id": _stable_id(basis),
        "pass_id": CURRENT_PASS_ID,
        "status": "UNRESOLVED",
        "classification": classify_failure(error),
        "observed_at_utc": utc_now(),
        **basis,
        "routing": {
            "generic_engine_expansion": "PREFERRED",
            "supplementary_autonomous_engine": "PLANNED_AFTER_CORE_EXHAUSTION",
            "declarative_integration_profile": "FUTURE_FALLBACK",
            "executable_integration_module": "LAST_RESORT",
        },
        "promotion_boundary": "This counterexample cannot alter accepted rules or customer artifacts without independent probes, holdouts, regression, and transactional promotion.",
    }
    destination = root / "08_RULE_MUTATION_ENGINE" / "real_ingestion_counterexamples" / f"{record['counterexample_id']}.json"
    write_json(destination, record)
    return record
