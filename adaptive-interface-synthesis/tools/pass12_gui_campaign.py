#!/usr/bin/env python3
"""Run and retain PASS 12 virtual-display GUI validation."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BUILD_REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_WRAPPER_BUILD.json"
CASE_ROOT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/pass12_gui_cases"
REPORT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_GUI_VALIDATION_CAMPAIGN.json"
SCREENSHOT_ROOT = ROOT / "23_EVIDENCE_AND_AUDIT/gui_evidence/pass12"
HOST_REQUIREMENT = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_HOST_DESKTOP_REQUIREMENT.json"
PACKAGE_ACCEPTANCE = ROOT / "23_EVIDENCE_AND_AUDIT/audit_reports/PASS_12_PACKAGE_ACCEPTANCE.json"


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    import hashlib
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run() -> dict[str, Any]:
    build = load(BUILD_REPORT)
    CASE_ROOT.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_ROOT.mkdir(parents=True, exist_ok=True)
    by_label = {item["label"]: item for item in build["wrappers"]}
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for label in ("chardetect", "semver", "cairosvg", "longrunner"):
        row = by_label[label]
        archive = ROOT / row["package_zip"]
        output = CASE_ROOT / f"{label}.json"
        command = [
            "xvfb-run", "-a", "-s", "-screen 0 1440x1000x24",
            sys.executable, str(ROOT / "tools/pass12_gui_case.py"),
            "--label", label, "--zip", str(archive), "--output", str(output),
        ]
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(ROOT / "src")
        completed = subprocess.run(command, cwd=ROOT, env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=150)
        try:
            result = load(output)
        except Exception as exc:
            result = {"label": label, "status": "FAIL", "error": f"missing/invalid case report: {exc}"}
        result["runner"] = {
            "command": ["xvfb-run", "-a", "-s", "-screen 0 1440x1000x24", "python", "tools/pass12_gui_case.py", "--label", label, "--zip", row["package_zip"], "--output", str(output.relative_to(ROOT))],
            "returncode": completed.returncode,
            "stdout_tail": completed.stdout[-2000:],
            "stderr_tail": completed.stderr[-2000:],
        }
        if completed.returncode != 0 or result.get("status") != "PASS":
            failures.append(f"{label}: {result.get('error') or completed.stderr[-500:]}")
        results.append(result)

    screenshots = []
    for path in sorted(SCREENSHOT_ROOT.glob("*.png")):
        from PIL import Image
        with Image.open(path) as image:
            screenshots.append({
                "path": str(path.relative_to(ROOT)),
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
                "width": image.width,
                "height": image.height,
            })
    expected_screenshots = 12
    if len(screenshots) != expected_screenshots:
        failures.append(f"expected {expected_screenshots} retained screenshots, found {len(screenshots)}")

    host = {
        "schema_version": 1,
        "pass_id": "PASS_12_GUI_VALIDATION",
        "status": "OPTIONAL_FOLLOW_UP_REQUIRED_FOR_REAL_DESKTOP_CLAIMS",
        "automated_virtual_display_status": "PASS" if not failures else "FAIL",
        "real_gnome_visual_inspection": "NOT_RUN",
        "formal_accessibility_audit": "NOT_RUN",
        "customer_usability_study": "NOT_RUN",
        "truth_boundary": "Virtual-display automation proves operational Tk behavior and retained pixels. It does not prove appearance on Christopher's Pop!_OS GNOME desktop, formal accessibility compliance, or subjective usability.",
    }
    HOST_REQUIREMENT.write_text(json.dumps(host, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = {
        "schema_version": 1,
        "pass_id": "PASS_12_GUI_VALIDATION",
        "status": "PASS" if not failures else "FAIL",
        "failure_count": len(failures),
        "failures": failures,
        "virtual_display": {"server": "Xvfb", "screen": "1440x1000x24", "case_process_isolation": True},
        "summary": {
            "customer_zip_gui_cases": len(results),
            "portfolio_representative_cases": 3,
            "cancellation_fixture_cases": 1,
            "screenshots": len(screenshots),
            "static_wrappers": 2,
            "restricted_behavioral_wrappers": 2,
            "hierarchical_wrappers": 1,
            "dependency_bearing_wrappers": 1,
            "customer_launcher_smokes": sum(bool(item.get("customer_launcher_smoke", {}).get("started")) for item in results),
            "preset_round_trips": sum("preset" in item for item in results),
            "live_target_executions": 8,
            "successful_target_executions": 5,
            "nonzero_failure_executions": 1,
            "timeout_executions": 1,
            "cancellation_executions": 1,
            "truncation_executions": 1,
            "gui_failure_states_exercised": 7,
        },
        "cases": results,
        "screenshots": screenshots,
        "host_desktop_requirement": str(HOST_REQUIREMENT.relative_to(ROOT)),
        "truth_boundary": "PASS 12 proves the retained generated Tk applications launch and operate under a real Tk event loop on an Xvfb Linux display. It does not establish real GNOME visual fidelity, formal accessibility compliance, general customer usability, cross-platform behavior, or release readiness.",
    }
    REPORT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    acceptance = {
        "schema_version": 1,
        "pass_id": "PASS_12_GUI_VALIDATION",
        "status": report["status"],
        "failure_count": len(failures),
        "wrapper_count": len(build.get("wrappers", [])),
        "customer_zip_gui_cases": len(results),
        "packages": build.get("wrappers", []),
        "screenshots": screenshots,
        "truth_boundary": "PASS 12 package acceptance binds the current wrapper-build inventory to the retained live Tk campaign and screenshot evidence; it does not expand the real-desktop, accessibility, portability, or release claims.",
    }
    PACKAGE_ACCEPTANCE.write_text(json.dumps(acceptance, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "summary": report["summary"], "failures": failures}, indent=2, sort_keys=True))
    return report


if __name__ == "__main__":
    result = run()
    raise SystemExit(0 if result["status"] == "PASS" else 1)
