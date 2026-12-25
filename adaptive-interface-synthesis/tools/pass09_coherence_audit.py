#!/usr/bin/env python3
"""Build or verify the PASS 09 whole-project coherence ledger."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from adaptive_interface_synthesis.coherence import build_coherence_ledger, write_coherence_ledger

DEFAULT = ROOT / "00_PROJECT_CONTROL/coherence_ledger.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT)
    args = parser.parse_args()
    current = build_coherence_ledger(ROOT)
    if args.verify:
        if not args.output.is_file():
            print("PASS 09 COHERENCE LEDGER: FAIL — missing retained ledger")
            return 1
        retained = json.loads(args.output.read_text(encoding="utf-8"))
        # Module line counts may move when only recovery prose changes; core semantic fields must match.
        for key in ("status", "failure_count", "canonical_owners", "versions", "schemas", "execution_audit", "packaging_audit", "pipeline_audit", "unresolved_references"):
            if retained.get(key) != current.get(key):
                print(f"PASS 09 COHERENCE LEDGER: FAIL — field drift: {key}")
                return 1
        print(f"PASS 09 COHERENCE LEDGER: {current['status']}")
        return 0 if current["status"] == "PASS" else 1
    write_coherence_ledger(ROOT, args.output)
    print(f"PASS 09 COHERENCE LEDGER: {current['status']} ({current['failure_count']} failures)")
    return 0 if current["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
