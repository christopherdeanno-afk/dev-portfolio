# START_HERE - 38 Developer Tools

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `B`
Folder path: `38_DEVELOPER_TOOLS`
Documentation state: `active`

Purpose:
Active private developer-tool area including real-export profiler/sampler and related inspection/build helpers. Development-only; never customer runtime material.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `c10df58e74676fea7df343cbeb89b466cf237d3f810b0a57970928e7b23907a3`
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
- `38_DEVELOPER_TOOLS`

<!-- BEGIN_SCOPED_TREE -->
```text
38_DEVELOPER_TOOLS/
├── archive_manager/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── attachment_inspector/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── audit_runner/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── benchmark_runner/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── database_browser/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── database_integrity_checker/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── diagnostic_bundle_creator/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── duplicate_inspector/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── evidence_browser/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── export_fixture_builder/
│   ├── BREADCRUMB.md
│   ├── chatgpt_export_probe.py
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   ├── test_chatgpt_export_probe.py
│   ├── TODO_FINISH_ME.md
│   └── USAGE.md
├── fixture_generator/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── forbidden_artifact_scanner/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── importer_inspector/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── migration_runner/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── migration_verifier/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── network_activity_checker/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── no_ai_dependency_checker/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── normalized_record_inspector/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── package_builder/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── parser_inspector/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── privacy_boundary_checker/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── project_tree_generator/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── project_truth_checker/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── provider_format_inspector/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── query_explainer/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── release_verifier/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── search_index_inspector/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── snapshot_creator/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── test_runner/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── workspace_creator/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── workspace_diff/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── BREADCRUMB.md
├── CHANGELOG.md
├── CHECKLIST.md
├── DESIGN_TO_DOC_ALIGNMENT.md
├── EVIDENCE_LOG.md
├── FILE_TREE.md
├── FILE_TREE.txt
├── HANDOFF.md
├── IMPLEMENTATION_PLAN.md
├── INCIDENT_AND_ESCALATION.md
├── QA_TEST_PLAN.md
├── README.md
├── RELEASE_GATE.md
├── REQUIREMENTS.md
├── START_HERE.md
├── TODO_FINISH_ME.md
└── WORKFLOW.md
```
<!-- END_SCOPED_TREE -->
