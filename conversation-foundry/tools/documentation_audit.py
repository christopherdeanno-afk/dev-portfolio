#!/usr/bin/env python3
"""Conversation Foundry documentation consistency audit.

This is private development tooling. It checks navigation/documentation presence,
standing documentation reminders, selected machine-truth coherence, local links,
and stale "planned scaffold" contradictions in activated Class-B areas.
It does not prove product correctness or release readiness.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import russian_doll as rd  # noqa: E402

DUTY_MARKER = "<!-- BEGIN_DOCUMENTATION_DUTY -->"
STOCK_SCAFFOLD = "PLANNED SCAFFOLD — NOT YET IMPLEMENTED OR VERIFIED"
CURRENT_PASS_DOCS = ["PROJECT_TRUTH.md", "CURRENT_STATUS.md", "HANDOFF.md", "STATUS_DASHBOARD.md"]
CONTROL_PASS_FILES = [
    "00_PROJECT_CONTROL/current_pass.json",
    "00_PROJECT_CONTROL/project_state.json",
    "00_PROJECT_CONTROL/current_product_scope.json",
    "00_PROJECT_CONTROL/supported_scope.json",
    "00_PROJECT_CONTROL/unsupported_scope.json",
    "00_PROJECT_CONTROL/truth_register/verified_claims.json",
    "00_PROJECT_CONTROL/truth_register/unverified_claims.json",
    "00_PROJECT_CONTROL/truth_register/restricted_claims.json",
    "00_PROJECT_CONTROL/truth_register/claim_evidence_map.json",
]


def load_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def requires_operational_docs(entry: dict) -> bool:
    return entry.get("documentation_state", "planned") in {"active", "partial"}


def audit() -> tuple[list[str], list[str], dict]:
    issues: list[str] = []
    warnings: list[str] = []
    cfg = rd.normalize_config(ROOT, rd.load_config(ROOT))

    required_root = ["DOCUMENTATION_DISCIPLINE.md", "CLI_VERSION.md"]
    for rel in required_root:
        if not (ROOT / rel).is_file():
            issues.append(f"missing required root documentation: {rel}")

    managed_count = 0
    class_counts = {"A": 0, "B": 0, "C": 0}
    for entry in cfg["managed_folders"]:
        managed_count += 1
        cls = entry["class"]
        class_counts[cls] = class_counts.get(cls, 0) + 1
        folder = rd.resolve_managed_folder(ROOT, entry["path"])
        for name in rd.CLASS_DOCS[cls]:
            if not (folder / name).is_file():
                issues.append(f"{entry['path']}: missing {name}")
        start = folder / "START_HERE.md"
        if start.is_file() and DUTY_MARKER not in start.read_text(encoding="utf-8"):
            issues.append(f"{entry['path']}: START_HERE missing documentation-duty marker")

        if cls == "B" and requires_operational_docs(entry):
            readme = folder / "README.md"
            handoff = folder / "HANDOFF.md"
            evidence_log = folder / "EVIDENCE_LOG.md"
            todo = folder / "TODO_FINISH_ME.md"
            if readme.is_file() and STOCK_SCAFFOLD in readme.read_text(encoding="utf-8"):
                issues.append(f"{entry['path']}: active/partial Class-B README still says planned scaffold")
            if handoff.is_file():
                h = handoff.read_text(encoding="utf-8")
                if re.search(r"Current status:\s*\nLast verified", h):
                    issues.append(f"{entry['path']}: active/partial Class-B HANDOFF is still blank template")
            if evidence_log.is_file():
                e = evidence_log.read_text(encoding="utf-8")
                if re.search(r"Date:\s*\nAction:\s*\nCommands:\s*\nArtifacts:\s*\nResult:\s*$", e):
                    issues.append(f"{entry['path']}: active/partial Class-B EVIDENCE_LOG is still blank template")
            if todo.is_file():
                t = todo.read_text(encoding="utf-8")
                if "implement missing logic" in t and "Current boundary:" not in t and "Pass " not in t:
                    issues.append(f"{entry['path']}: active/partial Class-B TODO is still generic template")

    # Current-pass machine truth must agree.
    current = load_json("00_PROJECT_CONTROL/current_pass.json")
    current_pass = int(current["pass"])
    evidence = current.get("evidence")
    if not evidence or not (ROOT / evidence).is_file():
        issues.append(f"current_pass evidence path missing: {evidence!r}")

    for rel in CONTROL_PASS_FILES:
        data = load_json(rel)
        value = data.get("pass", data.get("current_pass"))
        if value != current_pass:
            issues.append(f"{rel}: pass {value!r} != current pass {current_pass}")

    token = f"Pass {current_pass:02d}"
    token_upper = token.upper()
    for rel in CURRENT_PASS_DOCS:
        text = (ROOT / rel).read_text(encoding="utf-8")
        if token not in text and token_upper not in text:
            issues.append(f"{rel}: does not identify current {token}")

    # Local markdown-link integrity.
    link_count = 0
    missing_links = []
    pattern = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for md in ROOT.rglob("*.md"):
        try:
            text = md.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for match in pattern.finditer(text):
            target = match.group(1).strip().split("#", 1)[0]
            if not target or target.startswith("#") or re.match(r"^[a-z]+://", target, re.I) or target.startswith("mailto:"):
                continue
            target = target.replace("%20", " ")
            link_count += 1
            if not (md.parent / target).resolve().exists():
                missing_links.append(f"{md.relative_to(ROOT)} -> {match.group(1)}")
    issues.extend(f"broken local markdown link: {x}" for x in missing_links)

    stats = {
        "managed_folders": managed_count,
        "class_counts": class_counts,
        "current_pass": current_pass,
        "local_markdown_links_checked": link_count,
        "issues": len(issues),
        "warnings": len(warnings),
    }
    return issues, warnings, stats


def main() -> int:
    issues, warnings, stats = audit()
    print("DOCUMENTATION AUDIT")
    print("===================")
    print(json.dumps(stats, indent=2, sort_keys=True))
    if warnings:
        print("\nWARNINGS")
        for item in warnings:
            print(f"- {item}")
    if issues:
        print("\nISSUES")
        for item in issues:
            print(f"- {item}")
        return 1
    print("\nRESULT: PASS")
    print("Boundary: documentation consistency only; no product/release claim is implied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
