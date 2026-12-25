#!/usr/bin/env python3
"""Write or check semantic Russian Doll navigation for this scaffold.

Use --write only during initialization or a deliberate documentation migration.
Ordinary work uses --check so authored truth is not casually overwritten.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DOC_NAMES = {"START_HERE.md", "BREADCRUMB.md", "TODO_FINISH_ME.md", "README.md", "WORKFLOW.md", "CHECKLIST.md", "EVIDENCE_LOG.md", "CHANGELOG.md", "HANDOFF.md", "REQUIREMENTS.md", "IMPLEMENTATION_PLAN.md", "QA_TEST_PLAN.md", "RELEASE_GATE.md", "INCIDENT_AND_ESCALATION.md", "DESIGN_TO_DOC_ALIGNMENT.md", "MASTER_INDEX.md", "STATUS_DASHBOARD.md", "FILE_TREE.md", "FILE_TREE.txt", "PROPAGATION_MANIFEST.md"}


def load(root: Path) -> dict[str, Any]:
    return json.loads((root / "russian_doll_config.json").read_text(encoding="utf-8"))


def parent(path: str) -> str | None:
    if path == ".":
        return None
    value = Path(path).parent.as_posix()
    return "." if value == "." else value


def content(root: Path, entry: dict[str, Any], all_entries: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, str]:
    folder = root / entry["path"]
    ignored = set(config["tree"]["ignore_names"])
    payload = [f"`{item.name}{'/' if item.is_dir() else ''}`" for item in sorted(folder.iterdir(), key=lambda item: (item.is_file(), item.name.lower())) if item.name not in ignored and item.name not in DOC_NAMES]
    children = [candidate for candidate in all_entries if parent(candidate["path"]) == entry["path"]]
    child_lines = [f"`{child['path']}` — {child['purpose']}" for child in children]
    bullets = lambda items, empty: "\n".join(f"- {item}" for item in items) if items else f"- {empty}"
    common = f"FINISH_ME_STATUS: {config['policy']['finish_me_status']}\nFINISH_ME_ALERT: {config['policy']['finish_me_alert']}\n\nFolder path: `{entry['path']}`\nFolder class: `{entry['class']}`\n"
    try:
        project_state = json.loads((root / "00_PROJECT_CONTROL" / "project_state.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        project_state = {}
    state_name = project_state.get("state", "UNKNOWN")
    capability = project_state.get("capability_status", "UNKNOWN")
    release = project_state.get("release_decision", "BLOCKED")
    current_truth = project_state.get("current_truth", "Read root PROJECT_TRUTH.md for current bounded truth.")
    next_action = project_state.get("next_action", "Read root PROJECT_TRUTH.md before changing this scope.")
    snapshot = f"""## Reality Snapshot

STATE: `{state_name}`; CAPABILITY: `{capability}`; RELEASE: `{release}`.

WHAT CHANGED: {current_truth}

DONE: This folder has an explicit purpose, zero-context recovery route, and a truth-first documentation boundary. Local implementation exists only where retained local evidence says so.

NOT DONE: Planned local behavior remains unimplemented unless a local record names its exact evidence and supported boundary. Structural presence never proves capability.

EVIDENCE: Root `PROJECT_TRUTH.md`, `00_PROJECT_CONTROL/project_state.json`, and this folder's `START_HERE.md`; use local evidence for local claims.

BLOCKERS: General CLI support, dependency installation/resolution, untrusted execution safety, kernel sandboxing, real-desktop visual fidelity, formal accessibility, broad usability, broad platform/framework support, and release remain blocked.

NEXT ACTION: {next_action}
"""
    return {
        "README.md": f"# {entry['title']}\n\n{common}\n## Role\n\nLocal recovery and ownership boundary for this declared scope.\n\n## Purpose\n\n{entry['purpose']}\n\n## Local Payload\n\n{bullets(payload, 'No non-documentation payload is present.')}\n\n## Managed Children\n\n{bullets(child_lines, 'No direct managed child folders.')}\n\n## Documentation and Truth Rules\n\n- A folder name, empty path, placeholder, schema, or planned document is never evidence of implementation.\n- State what happened, what did not happen, what remains unfinished, and what evidence supports every claim.\n- Preserve failures and uncertainty; do not rewrite them into a pass.\n- Unknown, unsafe, or unsupported behavior must stop or be escalated rather than guessed.\n- Any human or machine entering here cold must be able to recover role, truth, evidence, blockers, and next action.\n\n## Use Notes\n\n- Read local `START_HERE.md`, README, and HANDOFF before acting.\n- Keep this scope inside its declared purpose.\n- After a meaningful change, update truth/evidence then run Russian Doll refresh, verify, navigation check, and project gate.\n\n{snapshot}",
        "TODO_FINISH_ME.md": f"# TODO — {entry['title']}\n\n{common}\n- [ ] Do not implement before the local boundary and evidence plan are explicit.\n- [ ] Record tests, failures, and remaining limits.\n- [ ] Update HANDOFF and root truth if this scope changes project claims.\n- [ ] Run recovery and gate checks.\n",
        "WORKFLOW.md": f"# Workflow — {entry['title']}\n\n1. Read root truth and local recovery documents.\n2. Define the narrow claim and stop conditions.\n3. Preserve inputs before a mutation or execution.\n4. Make one controlled change.\n5. Test; retain success, failure, and uncertainty.\n6. Update truth before handoff.\n7. Refresh, verify, check navigation, and gate from root.\n",
        "CHECKLIST.md": f"# Checklist — {entry['title']}\n\n- [ ] Purpose still matches payload.\n- [ ] Claim has an exact boundary and evidence.\n- [ ] Failure/unsupported behavior is explicit.\n- [ ] No historical evidence was silently overwritten.\n- [ ] Recovery docs and gate are current.\n",
        "EVIDENCE_LOG.md": f"# Evidence Log — {entry['title']}\n\n## Scaffold initialization\n\nResult: Semantic navigation exists. Product behavior is established only by root/local retained evidence.\n\n## Future entry template\n\nDate:\nClaim:\nInputs:\nCommands:\nArtifacts/hashes:\nResult:\nFailure/limits:\n",
        "CHANGELOG.md": f"# Changelog — {entry['title']}\n\n## Scaffold initialization\n\n- Created from the owner-supplied file-tree proposal.\n- Added Russian Doll recovery context.\n- No local behavior should be inferred without retained evidence.\n",
        "HANDOFF.md": f"# Handoff — {entry['title']}\n\n## Current Status\n\n- Read root `00_PROJECT_CONTROL/project_state.json`; local status depends on retained local evidence.\n\n## Folder Role\n\n- {entry['purpose']}\n\n## Known Blockers\n\n- No local behavior has an evidence-backed contract.\n- General automatic discovery, real-desktop visual fidelity, formal accessibility, dependency portability, untrusted execution safety, broad support, and release remain blocked beyond the bounded PASS 12 evidence.\n\n## Next Action\n\n- Read `PROJECT_TRUTH.md`, then define the smallest safe, testable action for this scope.\n",
        "REQUIREMENTS.md": f"# Requirements — {entry['title']}\n\n- This scope owns only work consistent with: {entry['purpose']}\n- It must preserve truth categories: observed, inferred, verified, contradicted, restricted, and unknown.\n- It must not create a capability claim from structural presence, generated text, or a non-evidenced test.\n- Unsupported and unsafe cases must fail closed.\n",
        "IMPLEMENTATION_PLAN.md": f"# Implementation Plan — {entry['title']}\n\n1. Confirm the local purpose against the owner-approved product thesis.\n2. Define one bounded contract and its evidence.\n3. Implement the smallest reversible step.\n4. Test success, failure, and boundary paths.\n5. Retain evidence and update truth/handoff.\n",
        "QA_TEST_PLAN.md": f"# QA Test Plan — {entry['title']}\n\n1. Define expected behavior and explicit rejection behavior.\n2. Define oracle, inputs, resource/time limits, and retained artifacts.\n3. Run controlled tests and preserve all outcomes.\n4. Verify no claim exceeds the evidence.\n",
        "RELEASE_GATE.md": f"# Release Gate — {entry['title']}\n\nDecision: **BLOCKED**\n\nThis scope cannot be released or represented as complete while it is scaffold-only or lacks an evidence-backed local contract.\n",
        "INCIDENT_AND_ESCALATION.md": f"# Incident and Escalation — {entry['title']}\n\nEscalate immediately if an original program is changed, evidence is lost, an unsafe action occurs, a claim is overstated, a secret is exposed, or a fail-closed boundary is bypassed. Preserve inputs, outputs, logs, hashes, and current state before repair.\n",
        "DESIGN_TO_DOC_ALIGNMENT.md": f"# Design-to-Documentation Alignment — {entry['title']}\n\nDesign boundary: {entry['purpose']}\n\nDocumentation boundary: Every local document must distinguish planned design from observed/verified behavior and name the evidence or blocker.\n",
        "MASTER_INDEX.md": f"# Master Index — {entry['title']}\n\n- `START_HERE.md` — recovery route and digest\n- `README.md` — purpose, payload, children, and current truth\n- `HANDOFF.md` — status, blockers, next action\n- `EVIDENCE_LOG.md` — retained claims and artifacts\n- `FILE_TREE.md` — generated inventory\n",
        "STATUS_DASHBOARD.md": f"# Status Dashboard — {entry['title']}\n\nOverall: read root `00_PROJECT_CONTROL/project_state.json`; release remains blocked.\n",
    }


def write(root: Path) -> int:
    config = load(root)
    all_entries = list(config["managed_folders"])
    changed = 0
    skipped = 0
    semantic_names = tuple(content(root, all_entries[0], all_entries, config).keys())
    for entry in all_entries:
        folder = root / entry["path"]
        readme = folder / "README.md"
        current = readme.read_text(encoding="utf-8") if readme.is_file() else ""
        complete = (
            "## Role" in current
            and "## Reality Snapshot" in current
            and config["policy"]["finish_me_status"] in current
            and all((folder / name).is_file() for name in semantic_names)
        )
        if complete:
            skipped += 1
            continue
        for name, value in content(root, entry, all_entries, config).items():
            (folder / name).write_text(value, encoding="utf-8")
            changed += 1
    print(f"Semantic navigation documents written: {changed}; complete folders skipped: {skipped}")
    return 0


def check(root: Path) -> int:
    config = load(root)
    required = ("## Role", "## Purpose", "## Local Payload", "## Managed Children", "## Documentation and Truth Rules", "## Reality Snapshot", "STATE:", "WHAT CHANGED:", "DONE:", "NOT DONE:", "EVIDENCE:", "BLOCKERS:", "NEXT ACTION:")
    failures: list[str] = []
    for entry in config["managed_folders"]:
        for name in ("README.md", "HANDOFF.md", "TODO_FINISH_ME.md", "REQUIREMENTS.md"):
            if not (root / entry["path"] / name).is_file():
                failures.append(f"{entry['path']}/{name} missing")
        readme = root / entry["path"] / "README.md"
        if readme.is_file():
            text = readme.read_text(encoding="utf-8")
            failures.extend(f"{entry['path']}/README.md lacks {token}" for token in required if token not in text)
    print(f"SEMANTIC NAVIGATION CHECK: {'PASS' if not failures else 'FAIL'}")
    for item in failures:
        print(f"- {item}")
    return 0 if not failures else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Write/check semantic Russian Doll navigation.")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--write", action="store_true")
    action.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        return write(args.root.resolve()) if args.write else check(args.root.resolve())
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError) as exc:
        print(f"SEMANTIC NAVIGATION ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
