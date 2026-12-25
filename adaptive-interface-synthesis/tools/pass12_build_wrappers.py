#!/usr/bin/env python3
"""Build the four retained PASS 12 GUI-validation wrappers from canonical inputs."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from adaptive_interface_synthesis.behavioral_discovery import BehavioralPromotionPipeline
from adaptive_interface_synthesis.external_pipeline import ExternalProjectSynthesisPipeline
from adaptive_interface_synthesis.gui_validation import validate_gui_contract
from adaptive_interface_synthesis.util import sha256_file, write_json

CORPUS = ROOT / "29_DATASETS_AND_CORPORA/pass08_external_distributions"
PASS11 = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass11_behavioral_promotion"
PACKAGE_ROOT = ROOT / "24_PACKAGING_AND_EXPORT/generated_packages/pass12_gui_validation"
FACTORY_ROOT = ROOT / "28_EXPERIMENTS/pass12_gui_validation/factory"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_WRAPPER_BUILD.json"
LONGRUNNER = ROOT / "27_FIXTURE_PROGRAMS/pass12_gui_fixtures/longrunner"


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def source(label: str) -> Path:
    return CORPUS / label / "payload"


def run() -> dict[str, Any]:
    for path in (PACKAGE_ROOT, FACTORY_ROOT):
        if path.exists():
            shutil.rmtree(path)
        path.mkdir(parents=True, exist_ok=True)

    semver = BehavioralPromotionPipeline(FACTORY_ROOT / "semver").run(
        source("semver_3_0_4"),
        PACKAGE_ROOT,
        discovery_report=load(PASS11 / "semver_3_0_4_discovery_1.json"),
        promotion=load(PASS11 / "semver_promotion.json"),
        verification_cases=[
            {"operation_id": "compare", "values": {"version1": "1.2.3", "version2": "2.0.0"}, "expected_returncode": 0, "expected_stdout": "-1"},
            {"operation_id": "bump.patch", "values": {"version": "2.3.4"}, "expected_returncode": 0, "expected_stdout": "2.3.5"},
        ],
    )
    cairosvg = BehavioralPromotionPipeline(FACTORY_ROOT / "cairosvg").run(
        source("cairosvg_2_8_2"),
        PACKAGE_ROOT,
        discovery_report=load(PASS11 / "cairosvg_2_8_2_discovery_1.json"),
        promotion=load(PASS11 / "cairosvg_promotion.json"),
        verification_cases=[
            {
                "operation_id": "root",
                "values": {"input": "$WORKSPACE/input.svg", "format": "svg", "output": "$WORKSPACE/output.svg"},
                "workspace_files": {"input.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="3" height="3"><rect width="3" height="3" fill="black"/></svg>\n'},
                "expected_returncode": 0,
                "expected_created": ["output.svg"],
            }
        ],
    )
    chardet = ExternalProjectSynthesisPipeline(FACTORY_ROOT / "chardet").run(
        source("chardet_5_2_0"), PACKAGE_ROOT, allow_help_probe=True, allow_behavioral_challenger=False
    )
    longrunner = ExternalProjectSynthesisPipeline(FACTORY_ROOT / "longrunner").run(
        LONGRUNNER, PACKAGE_ROOT, allow_help_probe=True, allow_behavioral_challenger=False
    )

    rows: list[dict[str, Any]] = []
    for label, result in (
        ("chardetect", chardet),
        ("semver", semver),
        ("cairosvg", cairosvg),
        ("longrunner", longrunner),
    ):
        model = load(Path(result.capability_model))
        contract = validate_gui_contract(model)
        rows.append(
            {
                "label": label,
                "package_directory": str(Path(result.package_directory).relative_to(ROOT)),
                "package_zip": str(Path(result.package_zip).relative_to(ROOT)),
                "package_sha256": sha256_file(Path(result.package_zip)),
                "model_schema": model["schema_version"],
                "model_version": model["model_version"],
                "gui_schema": model["gui"]["schema_version"],
                "support_source": model["support_source"]["kind"],
                "gui_contract": contract,
            }
        )

    report = {
        "schema_version": 1,
        "pass_id": "PASS_12_GUI_VALIDATION",
        "status": "PASS",
        "wrapper_count": len(rows),
        "representative_wrapper_count": 3,
        "cancellation_fixture_count": 1,
        "wrappers": rows,
        "truth_boundary": "These wrappers are built for PASS 12 GUI automation. Their GUI operation and execution claims require the separate live Tk campaign; this report alone is not visual or usability evidence.",
    }
    write_json(REPORT, report)
    print(json.dumps(report, indent=2, sort_keys=True))
    return report


if __name__ == "__main__":
    run()
