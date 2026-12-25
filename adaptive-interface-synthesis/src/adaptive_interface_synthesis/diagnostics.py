"""Internal diagnostic bundles and sanitized customer summaries for PASS 07."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .util import write_json


def build_diagnostic_bundle(
    path: Path,
    *,
    job_id: str,
    intake: dict[str, Any],
    identity: dict[str, Any],
    discovery: dict[str, Any],
    help_report: dict[str, Any] | None,
    probe_report: dict[str, Any] | None,
    model_validation: dict[str, Any],
    package_verification: dict[str, Any],
    benchmark: dict[str, Any],
) -> dict[str, Any]:
    bundle = {
        "schema_version": 1,
        "pass_id": "PASS_07_OPERATIONAL_HARDENING",
        "job_id": job_id,
        "status": "PASS",
        "intake": intake,
        "identity": identity,
        "discovery": discovery,
        "help_reconciliation": help_report or {"status": "NOT_RUN"},
        "autonomous_probes": probe_report or {"status": "NOT_RUN"},
        "model_validation": model_validation,
        "package_verification": package_verification,
        "benchmark": benchmark,
        "boundary": "Internal factory evidence; do not ship in customer packages.",
    }
    write_json(path, bundle)
    return bundle


def sanitized_diagnostic_summary(bundle: dict[str, Any]) -> dict[str, Any]:
    discovery = bundle.get("discovery", {})
    probes = bundle.get("autonomous_probes", {})
    benchmark = bundle.get("benchmark", {})
    return {
        "schema_version": 1,
        "pass_id": "PASS_07_OPERATIONAL_HARDENING",
        "status": bundle.get("status"),
        "operation_count": len(discovery.get("operations", [])) if isinstance(discovery, dict) else 0,
        "help_status": bundle.get("help_reconciliation", {}).get("status", "NOT_RUN"),
        "autonomous_probe_status": probes.get("status", "NOT_RUN"),
        "probe_counts": probes.get("summary", {}),
        "benchmark_counts": {
            "source_file_count": benchmark.get("source_file_count"),
            "operation_count": benchmark.get("operation_count"),
            "package_file_count": benchmark.get("package_file_count"),
        },
        "privacy_boundary": "Host paths, raw failures, command arguments, target output, and internal factory records are omitted.",
    }
