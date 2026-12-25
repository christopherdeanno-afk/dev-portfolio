# START_HERE - 00 Project Control

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `B`
Folder path: `00_PROJECT_CONTROL`
Documentation state: `active`

Purpose:
Active machine-readable project control through Pass 10, including shared-GUI host decision, risk boundaries, evidence mapping and changed-folder register.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `a8c3af5f84009c1a3517794bfa0b9bc8b3744801515c569c46affca967751fd3`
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
- `00_PROJECT_CONTROL`

<!-- BEGIN_SCOPED_TREE -->
```text
00_PROJECT_CONTROL/
├── architecture_decisions/
│   ├── accepted/
│   │   ├── ADR-0001-product-source-root.md
│   │   ├── ADR_0002_DESKTOP_TAURI_REACT_PYTHON_SIDECAR.md
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── proposed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rejected/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── superseded/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── ADR_0001_DUAL_GUI_HOST.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── decision_template.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── checklists/
│   ├── BREADCRUMB.md
│   ├── closure_checklist.md
│   ├── documentation_checklist.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── importer_checklist.md
│   ├── migration_checklist.md
│   ├── new_pass_checklist.md
│   ├── package_checklist.md
│   ├── performance_checklist.md
│   ├── privacy_checklist.md
│   ├── README.md
│   ├── release_checklist.md
│   ├── schema_change_checklist.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── verification_checklist.md
├── requirements/
│   ├── accessibility_requirements.md
│   ├── BREADCRUMB.md
│   ├── evidence_requirements.md
│   ├── export_requirements.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── first_vertical_slice_pass01.md
│   ├── functional_requirements.md
│   ├── import_requirements.md
│   ├── nonfunctional_requirements.md
│   ├── offline_requirements.md
│   ├── organization_requirements.md
│   ├── packaging_requirements.md
│   ├── portability_requirements.md
│   ├── privacy_requirements.md
│   ├── product_requirements.md
│   ├── README.md
│   ├── recovery_requirements.md
│   ├── search_requirements.md
│   ├── security_requirements.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── truth_register/
│   ├── BREADCRUMB.md
│   ├── claim_evidence_map.json
│   ├── disproven_claims.json
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── restricted_claims.json
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   ├── unverified_claims.json
│   └── verified_claims.json
├── active_experiments.json
├── active_risks.json
├── architectural_constraints.json
├── BREADCRUMB.md
├── changed_folders_pass_09_5.json
├── changed_folders_pass_10.json
├── CHANGELOG.md
├── CHECKLIST.md
├── current_pass.json
├── current_product_scope.json
├── current_workspace_pointer.txt
├── deferred_scope.json
├── DESIGN_TO_DOC_ALIGNMENT.md
├── EVIDENCE_LOG.md
├── FILE_TREE.md
├── FILE_TREE.txt
├── HANDOFF.md
├── IMPLEMENTATION_PLAN.md
├── INCIDENT_AND_ESCALATION.md
├── planned_scope.json
├── project_identity.json
├── project_state.json
├── QA_TEST_PLAN.md
├── README.md
├── RELEASE_GATE.md
├── REQUIREMENTS.md
├── START_HERE.md
├── supported_scope.json
├── TODO_FINISH_ME.md
├── unresolved_questions.json
├── unsupported_scope.json
├── V4_TOPOLOGY_ADAPTATION.md
├── WORKFLOW.md
├── WORKSPACE_BLUEPRINT_SOURCE.txt
└── WORKSPACE_BOOTSTRAP_EVIDENCE.md
```
<!-- END_SCOPED_TREE -->
