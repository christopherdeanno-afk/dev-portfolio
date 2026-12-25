# START_HERE - 40 Documentation

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `B`
Folder path: `40_DOCUMENTATION`
Documentation state: `active`

Purpose:
Active documentation/continuity area. Pass 09 formalizes documentation definition-of-done and machine consistency auditing while planned manuals remain scaffold until product behavior warrants them.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `ff1cae6a8b04c8d9efa03f2ba734ec553a85d41a3e3c5fb34cab91e27eaab20b`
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
- `40_DOCUMENTATION`

<!-- BEGIN_SCOPED_TREE -->
```text
40_DOCUMENTATION/
├── architecture/
│   ├── backup_architecture.md
│   ├── BREADCRUMB.md
│   ├── canonical_model_architecture.md
│   ├── deduplication_architecture.md
│   ├── end_to_end_data_flow.md
│   ├── evidence_architecture.md
│   ├── export_architecture.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── import_architecture.md
│   ├── indexing_architecture.md
│   ├── normalization_architecture.md
│   ├── organization_architecture.md
│   ├── packaging_architecture.md
│   ├── privacy_architecture.md
│   ├── provider_adapter_architecture.md
│   ├── query_architecture.md
│   ├── README.md
│   ├── recovery_architecture.md
│   ├── START_HERE.md
│   ├── storage_architecture.md
│   ├── system_overview.md
│   ├── TODO_FINISH_ME.md
│   └── trust_boundaries.md
├── concepts/
│   ├── BREADCRUMB.md
│   ├── canonical_conversation_model.md
│   ├── data_provenance.md
│   ├── duplicate_export_detection.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── full_text_search.md
│   ├── immutable_source_exports.md
│   ├── local_conversation_library.md
│   ├── lossless_normalization.md
│   ├── no_ai_runtime.md
│   ├── offline_first_operation.md
│   ├── provider_independent_storage.md
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── developer_manual/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── diagnostic_reference/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── diagrams/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── error_catalog/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── importer_authoring_manual/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── limitation_catalog/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── operator_manual/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── schema_reference/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── screenshots/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── search_reference/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── user_manual/
│   ├── advanced_search.md
│   ├── attachments.md
│   ├── backups.md
│   ├── beginner_guide.md
│   ├── bookmarks.md
│   ├── BREADCRUMB.md
│   ├── code_browser.md
│   ├── collections.md
│   ├── creating_a_library.md
│   ├── exporting.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── importing_chatgpt.md
│   ├── importing_claude.md
│   ├── importing_gemini.md
│   ├── moving_to_another_computer.md
│   ├── privacy.md
│   ├── README.md
│   ├── restoring.md
│   ├── searching.md
│   ├── START_HERE.md
│   ├── tags_and_folders.md
│   ├── TODO_FINISH_ME.md
│   └── troubleshooting.md
├── BREADCRUMB.md
├── CHANGELOG.md
├── CHECKLIST.md
├── DESIGN_TO_DOC_ALIGNMENT.md
├── EVIDENCE_LOG.md
├── FILE_TREE.md
├── FILE_TREE.txt
├── glossary.md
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
