# START_HERE - Experiment Template

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `B`
Folder path: `35_EXPERIMENTS/experiment_template`
Documentation state: `planned`

Purpose:
Planned coordination workspace for Experiment Template within 35 Experiments. Define scope, contracts, evidence, and ownership before treating it as implemented.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `4735fedfde618710e3906099039a278e64a3c55c6fbe5abd3dccb297e588d9ef`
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
- `FILE_TREE.md`
- `FILE_TREE.txt`

Ancestor chain (for upward propagation):
- `.`
- `35_EXPERIMENTS`
- `35_EXPERIMENTS/experiment_template`

<!-- BEGIN_SCOPED_TREE -->
```text
experiment_template/
├── evidence/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── inputs/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── actual_results.json
├── analysis.md
├── BREADCRUMB.md
├── CHANGELOG.md
├── CHECKLIST.md
├── conclusion.md
├── DESIGN_TO_DOC_ALIGNMENT.md
├── EVIDENCE_LOG.md
├── expected_results.json
├── FILE_TREE.md
├── FILE_TREE.txt
├── HANDOFF.md
├── hypothesis.md
├── IMPLEMENTATION_PLAN.md
├── INCIDENT_AND_ESCALATION.md
├── limitations.md
├── procedure.md
├── QA_TEST_PLAN.md
├── README.md
├── RELEASE_GATE.md
├── REQUIREMENTS.md
├── scope.json
├── START_HERE.md
├── TODO_FINISH_ME.md
└── WORKFLOW.md
```
<!-- END_SCOPED_TREE -->
