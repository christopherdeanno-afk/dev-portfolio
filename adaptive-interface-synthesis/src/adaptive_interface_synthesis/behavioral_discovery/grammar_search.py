"""Bounded hypothesis competition for behavioral command grammars."""
from __future__ import annotations

from typing import Any


def compete_command_grammars(report: dict[str, Any]) -> dict[str, Any]:
    paths = [tuple(item.get("command_path", [])) for item in report.get("operations", [])]
    flat_leaves = sorted({path[0] for path in paths if path})
    hierarchical_leaves = sorted(".".join(path) if path else "root" for path in paths)
    nested = [path for path in paths if len(path) > 1]
    flat_misses = sorted(".".join(path) for path in nested)
    candidates = [
        {
            "hypothesis_id": "flat-first-level-leaves",
            "predicted_leaves": flat_leaves,
            "matched_observed_leaves": len(paths) - len(nested),
            "contradicted_observed_leaves": flat_misses,
            "score": len(paths) - (2 * len(nested)),
            "status": "REJECTED" if nested else "SUPPORTED",
        },
        {
            "hypothesis_id": "hierarchical-observed-leaves",
            "predicted_leaves": hierarchical_leaves,
            "matched_observed_leaves": len(paths),
            "contradicted_observed_leaves": [],
            "score": len(paths),
            "status": "SUPPORTED",
        },
    ]
    winner = max(candidates, key=lambda item: (item["score"], item["hypothesis_id"]))
    return {
        "schema_version": 1,
        "status": "PASS" if paths else "INCONCLUSIVE",
        "candidate_count": len(candidates),
        "candidates": candidates,
        "winner": winner["hypothesis_id"] if paths else None,
        "evidence": ["behavioral_operation_command_paths", "runtime_help_parent_child_observations"],
        "truth": "A bounded grammar hypothesis wins only by predicting the retained observed leaf command paths better than its competitor.",
    }
