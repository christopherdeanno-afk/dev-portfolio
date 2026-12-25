# START_HERE - Requirements

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `C`
Folder path: `00_PROJECT_CONTROL/requirements`
Documentation state: `planned`

Purpose:
Planned leaf workspace for Requirements within 00 Project Control. Add only bounded, evidence-backed work when this scope becomes active.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `e526d788d7e14fdfd39e8caf1b4a78665d14df5895e4c011ef343126bb2ff377`
- Propagated at UTC: `2026-08-09T21:58:39Z`
- Rule: any file change requires regeneration so root START_HERE digest stays current

Command quickstart:
1. `python3 tools/russian_doll.py sync`
2. `python3 tools/russian_doll.py scaffold`
3. `python3 tools/russian_doll.py refresh`
4. `python3 tools/russian_doll.py verify`
5. `python3 tools/russian_doll.py doctor`
6. `python3 tools/russian_doll.py fullpass`
7. `python3 tools/russian_doll.py upgrade`
8. Open `CLI_VERSION.md` in project root for full CLI reference

Mandatory first actions:
1. Open this file
2. Open local BREADCRUMB.md
3. Open local TODO_FINISH_ME.md
4. Follow WORKFLOW.md if present
5. Sync docs upward after changes

Audit-first chain cycle:
1. audit current folder state first
2. rebuild or normalize from top down
3. every substantively changed folder must update its russian-doll chain docs
4. continue downward and repeat

<!-- BEGIN_DOCUMENTATION_DUTY -->
Documentation duty — standing rule:
- Read local START_HERE/BREADCRUMB/TODO plus relevant contracts before substantive edits.
- After substantive work, update the local human-written docs that own changed truth: README/TODO and, for Class A/B scopes, evidence/changelog/handoff/requirements as applicable.
- Propagate changed status, evidence, blockers, and non-claims to the nearest Class B/A ancestors and project-root truth/control documents.
- Planned scaffold may remain compact, but activated behavior must not remain described as merely planned. Never turn a plan, folder name, or green navigation check into a product claim.
- Run `python3 tools/documentation_audit.py`, then Russian Doll refresh/verify before handoff.
- Project-root `DOCUMENTATION_DISCIPLINE.md` is the authoritative documentation contract.
<!-- END_DOCUMENTATION_DUTY -->

Required docs in this folder:
- `START_HERE.md`
- `BREADCRUMB.md`
- `TODO_FINISH_ME.md`
- `README.md`
- `FILE_TREE.md`
- `FILE_TREE.txt`

Ancestor chain (for upward propagation):
- `.`
- `00_PROJECT_CONTROL`
- `00_PROJECT_CONTROL/requirements`

<!-- BEGIN_SCOPED_TREE -->
```text
requirements/
├── accessibility_requirements.md
├── BREADCRUMB.md
├── evidence_requirements.md
├── export_requirements.md
├── FILE_TREE.md
├── FILE_TREE.txt
├── first_vertical_slice_pass01.md
├── functional_requirements.md
├── import_requirements.md
├── nonfunctional_requirements.md
├── offline_requirements.md
├── organization_requirements.md
├── packaging_requirements.md
├── portability_requirements.md
├── privacy_requirements.md
├── product_requirements.md
├── README.md
├── recovery_requirements.md
├── search_requirements.md
├── security_requirements.md
├── START_HERE.md
└── TODO_FINISH_ME.md
```
<!-- END_SCOPED_TREE -->
