#!/usr/bin/env python3
"""Fill Russian Doll navigation docs with workbench-specific context.

The scaffold/refresh cycle owns START_HERE and file tree snapshots. This script
owns the semantic docs: README, BREADCRUMB, TODO, workflow, handoff, status,
release gate, and related control files. It processes deepest folders first so
lower-layer source context is written before ancestor summaries.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "russian_doll_config.json"
TODAY = "2026-06-15"

DOC_NAMES = {
    "START_HERE.md",
    "BREADCRUMB.md",
    "TODO_FINISH_ME.md",
    "README.md",
    "WORKFLOW.md",
    "CHECKLIST.md",
    "EVIDENCE_LOG.md",
    "CHANGELOG.md",
    "HANDOFF.md",
    "REQUIREMENTS.md",
    "IMPLEMENTATION_PLAN.md",
    "QA_TEST_PLAN.md",
    "RELEASE_GATE.md",
    "INCIDENT_AND_ESCALATION.md",
    "DESIGN_TO_DOC_ALIGNMENT.md",
    "MASTER_INDEX.md",
    "STATUS_DASHBOARD.md",
    "FILE_TREE.md",
    "FILE_TREE.txt",
    "PROPAGATION_MANIFEST.md",
}


def rel(folder: Path) -> str:
    value = folder.relative_to(ROOT).as_posix()
    return "." if value == "." else value


def depth(path_str: str) -> int:
    return 0 if path_str == "." else len(Path(path_str).parts)


def managed_entries() -> list[dict]:
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    return cfg["managed_folders"]


def children_for(path_str: str, all_paths: list[str]) -> list[str]:
    if path_str == ".":
        parent = Path(".")
    else:
        parent = Path(path_str)
    children = []
    for candidate in all_paths:
        if candidate == path_str:
            continue
        cpath = Path(candidate)
        try:
            cpath.relative_to(parent)
        except ValueError:
            continue
        if cpath.parent == parent:
            children.append(candidate)
    return sorted(children)


def parent_for(path_str: str) -> str:
    if path_str == ".":
        return "."
    parent = Path(path_str).parent.as_posix()
    return "." if parent == "." else parent


def local_payload(folder: Path) -> tuple[list[str], list[str]]:
    files = []
    dirs = []
    for child in sorted(folder.iterdir(), key=lambda p: (p.is_file(), p.name.lower())):
        if child.name in {".git", ".venv", "__pycache__"}:
            continue
        if child.is_dir():
            dirs.append(child.name + "/")
        elif child.name not in DOC_NAMES:
            files.append(child.name)
    return dirs, files


def page_range_from_path(path_str: str) -> str:
    match = re.search(r"chunk_(\d{3})_pages_(\d{3})_(\d{3})$", path_str)
    if not match:
        return ""
    return f"pages {match.group(2)}-{match.group(3)}"


def role_for(path_str: str) -> str:
    if path_str == ".":
        return "Project root and global recovery entrypoint."
    if path_str == "00_original_source_copies":
        return "Raw preservation layer. This is not the edited manuscript structure."
    if path_str.endswith("current_workspace_full_copy"):
        return "Full unchanged copy of the current workspace."
    if path_str.endswith("01_project_control"):
        return "Layer 01 of the genealogy: top-level project control."
    if path_str.endswith("02_page_numbered_working_manuscript"):
        return "Layer 02 of the genealogy: page-numbered manuscript workspace."
    if "/pages/chunk_" in path_str:
        return f"Manuscript chunk folder for {page_range_from_path(path_str)}."
    if path_str.endswith("03_current_synthesis_and_navigation"):
        return "Layer 03 of the genealogy: current synthesis and navigation."
    if path_str.endswith("04_rebuilt_master_derivative_work"):
        return "Layer 04 of the genealogy: rebuilt master derivative work."
    if path_str.endswith("05_strict_derivation_derivative_work"):
        return "Layer 05 of the genealogy: strict derivation derivative work."
    if path_str.endswith("06_proofs_rebuttals_and_status_maps"):
        return "Layer 06 of the genealogy: proofs, rebuttals, and status maps."
    if path_str.endswith("07_qcd_cosmology_closure_derivative_work"):
        return "Layer 07 of the genealogy: QCD/cosmology closure branch."
    if path_str.endswith("08_complete_v3_law_source_trunk"):
        return "Layer 08 of the genealogy: V3 complete law source trunk."
    if path_str.endswith("09_prior_complete_law_versions"):
        return "Layer 09 of the genealogy: prior complete versions below V3."
    if path_str.endswith("10_antecedent_source_work"):
        return "Layer 10 of the genealogy: deepest antecedent source work."
    if path_str.endswith("speedoflighttheory_full_copy"):
        return "Unchanged old speedoflighttheory source copy."
    if path_str.endswith("_files"):
        return "Payload folder holding copied source files for its parent layer."
    if path_str.endswith("compiled_exports"):
        return "Generated master manuscript and future DOCX/PDF export area."
    if path_str.endswith("pages"):
        return "Container for 25-page manuscript chunk folders."
    if path_str.endswith("reports"):
        return "Russian Doll command evidence and verification reports."
    if path_str.endswith("tools"):
        return "Local automation tools for this workbench."
    return "Managed Russian Doll folder in the manuscript workbench."


def lines_list(items: list[str], empty: str) -> str:
    if not items:
        return f"- {empty}\n"
    return "".join(f"- `{item}`\n" for item in items)


def write(path: Path, text: str) -> None:
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def render_docs(entry: dict, all_paths: list[str]) -> dict[str, str]:
    path_str = entry["path"]
    folder = ROOT if path_str == "." else ROOT / path_str
    parent = parent_for(path_str)
    children = children_for(path_str, all_paths)
    dirs, files = local_payload(folder)
    title = entry["title"]
    purpose = entry["purpose"]
    role = role_for(path_str)
    page_range = page_range_from_path(path_str)

    payload_summary = lines_list(dirs + files, "No non-Russian-Doll payload files in this folder.")
    child_summary = lines_list(children, "No managed child folders.")

    readme = f"""# {title}

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: FINISH ME! THIS FOLDER IS NOT PRODUCTION READY.

Folder path: `{path_str}`
Folder class: `{entry['class']}`

## Role
{role}

## Purpose
{purpose}

## Local Payload
{payload_summary}
## Managed Children
{child_summary}
## Use Notes
- Treat copied source files as preserved evidence unless a future edit pass explicitly creates an edited derivative.
- Use `START_HERE.md` for current digest, required docs, and scoped tree state.
- Run `python3 tools/russian_doll.py refresh` from the project root after changing this folder.
"""

    breadcrumb = f"""# BREADCRUMB - {title}

Current folder: `{path_str}`
Parent folder: `{parent}`
Role: {role}

## Recovery Route
1. Open local `START_HERE.md`.
2. Open local `TODO_FINISH_ME.md`.
3. If context is still unclear, climb to `{parent}/START_HERE.md`.
4. Return downward through the managed child list when continuing work.

## Genealogy Rule
This project is organized as a 10-layer causal genealogy. Deep folders hold earlier source material; higher folders hold newer derivative work and manuscript organization.
"""

    if "/pages/chunk_" in path_str:
        todo_specific = f"- [ ] Line edit {page_range}.\n- [ ] Check that claims in {page_range} cite or point back to their source layer.\n- [ ] Mark unresolved physics or wording issues in this folder before editing ancestor docs."
    elif path_str.endswith("10_antecedent_source_work") or path_str.endswith("speedoflighttheory_full_copy"):
        todo_specific = "- [ ] Preserve old source wording unless making an explicit derivative copy.\n- [ ] Identify which antecedent files feed V3.\n- [ ] Add notes for any source file that should be promoted into the manuscript."
    elif path_str.endswith("08_complete_v3_law_source_trunk") or path_str.endswith("v3_source_trunk_files"):
        todo_specific = "- [ ] Treat V3 as the trunk source for newer derivative work.\n- [ ] Map V3 claims to later strict/proof/closure files.\n- [ ] Flag any derivative claim that is not traceable to V3 or a declared later extension."
    else:
        todo_specific = "- [ ] Replace any remaining generic scaffold wording.\n- [ ] Review local payload for source-to-derivative placement.\n- [ ] Update ancestor summaries after local edits."

    todo = f"""# TODO - FINISH ME

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: FINISH ME! THIS FOLDER IS NOT PRODUCTION READY.

## Completed Setup
- [x] Folder is managed by `russian_doll_config.json`.
- [x] Full Russian Doll doc stack is present.
- [x] Local purpose and breadcrumb were filled for initial navigation.

## Local Work
{todo_specific}

## Release Blockers
- [ ] Human/theory-owner review of source placement is still required.
- [ ] Final manuscript pagination and export format are not yet release-approved.
- [ ] Russian Doll `verify` must pass after the next edit cycle.
"""

    workflow = f"""# WORKFLOW

1. Read `START_HERE.md` for current digest and scoped tree.
2. Read `README.md` for folder role and payload.
3. Work locally only inside the folder's declared scope.
4. Update `TODO_FINISH_ME.md`, `CHANGELOG.md`, `EVIDENCE_LOG.md`, and `HANDOFF.md`.
5. From project root, run `python3 tools/russian_doll.py refresh`.
6. From project root, run `python3 tools/russian_doll.py verify --report reports/VERIFY_AFTER_EDIT.md`.

Folder role:
{role}
"""

    checklist = f"""# CHECKLIST

- [x] Folder exists in managed Russian Doll tree.
- [x] Full documentation stack exists in this folder.
- [x] Purpose is defined.
- [x] Breadcrumb route is defined.
- [x] Local payload inventory is visible through `FILE_TREE.md`.
- [ ] Editorial/theory review complete.
- [ ] Release gate passed.
"""

    evidence = f"""# EVIDENCE LOG

## {TODAY}

Action:
- Created or refreshed this folder as part of the Causal Coherence Manuscript Workbench.

Commands:
- `python3 tools/build_page_chunks.py`
- `python3 tools/russian_doll.py sync`
- `python3 tools/russian_doll.py fullpass --report reports/INITIAL_FULLPASS.md`

Artifacts:
- Local Russian Doll docs.
- Local `FILE_TREE.md` and `FILE_TREE.txt`.
- Project report `reports/INITIAL_FULLPASS.md`.

Result:
- Initial scaffold and verification completed before semantic doc fill.
"""

    changelog = f"""# CHANGELOG

## {TODAY}
- Initialized this folder in the 10-layer Causal Coherence Russian Doll workbench.
- Filled semantic navigation docs with folder role, genealogy position, payload notes, and release blockers.
"""

    handoff = f"""# HANDOFF

Current status:
- Managed and scaffolded.
- Semantic navigation docs have been filled for initial AI recovery.

Folder role:
- {role}

Known blockers:
- Final theory/editorial review has not been completed.
- Release gate remains blocked until manuscript review and final export decisions are made.

Next action:
- Review local payload, then update this folder's TODO and ancestor summaries before the next verify pass.
"""

    requirements = f"""# REQUIREMENTS

## Functional
- This folder must be recoverable by opening `START_HERE.md`, `BREADCRUMB.md`, and `TODO_FINISH_ME.md`.
- This folder must keep its payload within the declared purpose: {purpose}
- Any content edit must be followed by Russian Doll refresh and verify.

## Non-Functional
- Preserve original source copies unchanged unless creating a clearly named derivative.
- Keep source genealogy explicit: antecedent work -> prior complete versions -> V3 trunk -> derivative branches -> manuscript pages.
- Avoid ambiguous movement of files between layers without recording the change in `CHANGELOG.md`.
"""

    implementation = f"""# IMPLEMENTATION PLAN

1. Preserve or edit local payload according to this folder's role.
2. Record any source placement decision in `EVIDENCE_LOG.md`.
3. Update local `README.md`, `TODO_FINISH_ME.md`, and `HANDOFF.md`.
4. Propagate context upward by running Russian Doll refresh.
5. Verify the workbench before handoff.
"""

    qa = f"""# QA TEST PLAN

1. Confirm this folder appears in `russian_doll_config.json`.
2. Confirm all required docs exist locally.
3. Confirm `FILE_TREE.md` reflects the current payload.
4. Confirm root `START_HERE.md` has a current project digest after edits.
5. Run `python3 tools/russian_doll.py verify --report reports/VERIFY_AFTER_EDIT.md`.
"""

    release = f"""# RELEASE GATE

Decision: BLOCKED

Reason:
- This is an initialized manuscript workbench, not a final release.

Required before pass:
- Theory-owner review of source genealogy and file placement.
- Editorial review of page-numbered manuscript chunks.
- Final export format decision for DOCX/PDF/manuscript delivery.
- Passing Russian Doll verify report after all edits.
"""

    incident = f"""# INCIDENT AND ESCALATION

## Sev1
- Source material is lost, overwritten, or moved without traceability.

## Sev2
- Russian Doll verification fails and cannot be repaired by `sync`, `refresh`, or `fullpass`.

## Sev3
- A folder role, source lineage, or manuscript chunk boundary is unclear.

## Escalation
- Stop editing the affected folder.
- Record the issue in local `TODO_FINISH_ME.md` and `EVIDENCE_LOG.md`.
- Repair from the nearest verified source copy or ask the theory owner for placement guidance.
"""

    alignment = f"""# DESIGN TO DOC ALIGNMENT

## Intended Design
- The folder tree is a 10-layer genealogy.
- Deepest layers preserve antecedent and prior source material.
- V3 is the source trunk.
- Higher layers contain derivative proof, closure, synthesis, and page-numbered manuscript work.
- Every folder has a full Russian Doll doc stack for AI navigation.

## This Folder Alignment
- Role: {role}
- Purpose: {purpose}
- Parent: `{parent}`
- Managed children: `{len(children)}`

## Current Gaps
- Human review is still needed to approve final naming, chunking, and manuscript release readiness.
"""

    master = f"""# MASTER INDEX

- `START_HERE.md`
- `README.md`
- `BREADCRUMB.md`
- `TODO_FINISH_ME.md`
- `WORKFLOW.md`
- `CHECKLIST.md`
- `EVIDENCE_LOG.md`
- `CHANGELOG.md`
- `HANDOFF.md`
- `REQUIREMENTS.md`
- `IMPLEMENTATION_PLAN.md`
- `QA_TEST_PLAN.md`
- `RELEASE_GATE.md`
- `INCIDENT_AND_ESCALATION.md`
- `DESIGN_TO_DOC_ALIGNMENT.md`
- `STATUS_DASHBOARD.md`
- `FILE_TREE.md`
- `FILE_TREE.txt`
"""

    status = f"""# STATUS DASHBOARD

Overall: INCOMPLETE

Russian Doll:
- Managed: yes
- Full doc stack: yes
- Last known fullpass report: `reports/INITIAL_FULLPASS.md`

Content:
- Role: {role}
- Local payload entries: `{len(dirs) + len(files)}`
- Managed child folders: `{len(children)}`

Release:
- Gate: blocked pending human/theory-owner review and final manuscript export decision.
"""

    return {
        "README.md": readme,
        "BREADCRUMB.md": breadcrumb,
        "TODO_FINISH_ME.md": todo,
        "WORKFLOW.md": workflow,
        "CHECKLIST.md": checklist,
        "EVIDENCE_LOG.md": evidence,
        "CHANGELOG.md": changelog,
        "HANDOFF.md": handoff,
        "REQUIREMENTS.md": requirements,
        "IMPLEMENTATION_PLAN.md": implementation,
        "QA_TEST_PLAN.md": qa,
        "RELEASE_GATE.md": release,
        "INCIDENT_AND_ESCALATION.md": incident,
        "DESIGN_TO_DOC_ALIGNMENT.md": alignment,
        "MASTER_INDEX.md": master,
        "STATUS_DASHBOARD.md": status,
    }


def main() -> int:
    entries = managed_entries()
    all_paths = [entry["path"] for entry in entries]
    for entry in sorted(entries, key=lambda item: depth(item["path"]), reverse=True):
        folder = ROOT if entry["path"] == "." else ROOT / entry["path"]
        docs = render_docs(entry, all_paths)
        for name, text in docs.items():
            write(folder / name, text)
    print(f"Filled semantic docs for {len(entries)} folders at {dt.datetime.now().isoformat()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
