#!/usr/bin/env python3
"""Migrate retained PASS 08 external rejections into the PASS 09 disagreement bridge."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.disagreement_bridge import record_disagreement
from adaptive_interface_synthesis.errors import UnsupportedProgram
from adaptive_interface_synthesis.util import write_json

REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_08_EXTERNAL_CORPUS_CAMPAIGN.json"
DESTINATION = ROOT / "08_RULE_MUTATION_ENGINE/real_ingestion_counterexamples"


def main() -> int:
    campaign = json.loads(REPORT.read_text(encoding="utf-8"))
    DESTINATION.mkdir(parents=True, exist_ok=True)
    records = []
    for index, item in enumerate(campaign.get("rejected", []), start=1):
        source_name = f"{item['distribution']}=={item['version']}::{item['entry_point']}"
        error = UnsupportedProgram(item["error"], details=item.get("details") or {})
        record = record_disagreement(
            ROOT,
            job_id=f"pass08-retained-rejection-{index:02d}",
            source_name=source_name,
            source_tree_sha256=item["source_tree_before"],
            stage="PASS_08_RETAINED_EXTERNAL_CORPUS",
            error=error,
            details={
                "retained_campaign": str(REPORT.relative_to(ROOT)),
                "distribution": item["distribution"],
                "version": item["version"],
                "entry_point": item["entry_point"],
                "explicit_selection": item["explicit_selection"],
                "source_immutable": item["source_immutable"],
                "original_details": item.get("details") or {},
            },
        )
        # The observation occurred in the retained PASS 08 campaign.  Use a stable
        # provenance label rather than claiming a new wall-clock observation.
        record["observed_at_utc"] = "RETAINED_PASS_08_CAMPAIGN_EVIDENCE"
        record["migration"] = {
            "kind": "lossless_counterexample_contract_migration",
            "source_pass": "PASS_08_EXTERNAL_CORPUS_EXPANSION",
            "target_pass": "PASS_09_WHOLE_PROJECT_COHERENCE",
            "new_target_execution_performed": False,
        }
        path = DESTINATION / f"{record['counterexample_id']}.json"
        write_json(path, record)
        records.append(record)
    summary = {
        "schema_version": 1,
        "pass_id": "PASS_09_WHOLE_PROJECT_COHERENCE",
        "status": "PASS" if len(records) == 4 else "FAIL",
        "source_report": str(REPORT.relative_to(ROOT)),
        "record_count": len(records),
        "counterexample_ids": [record["counterexample_id"] for record in records],
        "truth_boundary": "These are lossless migrations of retained PASS 08 failures; no new target executions or autonomous repairs are claimed.",
    }
    write_json(ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_09_DISAGREEMENT_MIGRATION.json", summary)
    print(f"PASS 09 DISAGREEMENT MIGRATION: {summary['status']} ({len(records)}/4)")
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
