# START_HERE - Conversation Foundry Development Root

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `A`
Folder path: `.`
Documentation state: `active`

Purpose:
Development command center for Conversation Foundry. Pass 10 activates one canonical host-agnostic React GUI plus a constrained lightweight development host while preserving the production Tauri + Python sidecar direction and the V4 navigation integrity contract. Russian Doll and development-host tooling remain private development infrastructure.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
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
- `MASTER_INDEX.md`
- `STATUS_DASHBOARD.md`
- `FILE_TREE.md`
- `FILE_TREE.txt`

Ancestor chain (for upward propagation):
- `.`

<!-- BEGIN_SCOPED_TREE -->
```text
CONVERSATION_FOUNDRY_DEVELOPMENT_WORKSPACE/
├── 00_PROJECT_CONTROL/
│   ├── architecture_decisions/
│   │   ├── accepted/
│   │   │   ├── ADR-0001-product-source-root.md
│   │   │   ├── ADR_0002_DESKTOP_TAURI_REACT_PYTHON_SIDECAR.md
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── proposed/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── rejected/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── superseded/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── ADR_0001_DUAL_GUI_HOST.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── decision_template.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── checklists/
│   │   ├── BREADCRUMB.md
│   │   ├── closure_checklist.md
│   │   ├── documentation_checklist.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── importer_checklist.md
│   │   ├── migration_checklist.md
│   │   ├── new_pass_checklist.md
│   │   ├── package_checklist.md
│   │   ├── performance_checklist.md
│   │   ├── privacy_checklist.md
│   │   ├── README.md
│   │   ├── release_checklist.md
│   │   ├── schema_change_checklist.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── verification_checklist.md
│   ├── requirements/
│   │   ├── accessibility_requirements.md
│   │   ├── BREADCRUMB.md
│   │   ├── evidence_requirements.md
│   │   ├── export_requirements.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── first_vertical_slice_pass01.md
│   │   ├── functional_requirements.md
│   │   ├── import_requirements.md
│   │   ├── nonfunctional_requirements.md
│   │   ├── offline_requirements.md
│   │   ├── organization_requirements.md
│   │   ├── packaging_requirements.md
│   │   ├── portability_requirements.md
│   │   ├── privacy_requirements.md
│   │   ├── product_requirements.md
│   │   ├── README.md
│   │   ├── recovery_requirements.md
│   │   ├── search_requirements.md
│   │   ├── security_requirements.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── truth_register/
│   │   ├── BREADCRUMB.md
│   │   ├── claim_evidence_map.json
│   │   ├── disproven_claims.json
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── restricted_claims.json
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   ├── unverified_claims.json
│   │   └── verified_claims.json
│   ├── active_experiments.json
│   ├── active_risks.json
│   ├── architectural_constraints.json
│   ├── BREADCRUMB.md
│   ├── changed_folders_pass_09_5.json
│   ├── changed_folders_pass_10.json
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── current_pass.json
│   ├── current_product_scope.json
│   ├── current_workspace_pointer.txt
│   ├── deferred_scope.json
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── planned_scope.json
│   ├── project_identity.json
│   ├── project_state.json
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── supported_scope.json
│   ├── TODO_FINISH_ME.md
│   ├── unresolved_questions.json
│   ├── unsupported_scope.json
│   ├── V4_TOPOLOGY_ADAPTATION.md
│   ├── WORKFLOW.md
│   ├── WORKSPACE_BLUEPRINT_SOURCE.txt
│   └── WORKSPACE_BOOTSTRAP_EVIDENCE.md
├── 01_PRODUCT_MODEL/
│   ├── feature_catalog/
│   │   ├── deferred/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── experimental/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── planned/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── rejected/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── required/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── personas/
│   │   ├── archive_power_user.md
│   │   ├── BREADCRUMB.md
│   │   ├── developer.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── heavy_ai_user.md
│   │   ├── privacy_sensitive_user.md
│   │   ├── README.md
│   │   ├── researcher.md
│   │   ├── START_HERE.md
│   │   ├── student.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── writer.md
│   ├── product_state_model/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── workflows/
│   │   ├── backup_library.md
│   │   ├── BREADCRUMB.md
│   │   ├── export_content.md
│   │   ├── extract_code.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── first_import.md
│   │   ├── first_launch.md
│   │   ├── inspect_conversation.md
│   │   ├── migrate_computer.md
│   │   ├── organize_library.md
│   │   ├── README.md
│   │   ├── repeat_import.md
│   │   ├── restore_library.md
│   │   ├── search_and_retrieve.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── CORE_WORKFLOWS.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── NON_GOALS.md
│   ├── PRODUCT_BOUNDARIES.md
│   ├── PRODUCT_PRINCIPLES.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   ├── USER_JOBS_TO_BE_DONE.md
│   └── WORKFLOW.md
├── 02_INTAKE/
│   ├── accepted/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── ambiguous/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── completed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── detected/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── DROP_EXPORTS_HERE/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── intake_errors/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── intake_hashes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── intake_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── intake_manifests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── intake_policies/
│   │   ├── allowed_formats.json
│   │   ├── archive_handling.json
│   │   ├── BREADCRUMB.md
│   │   ├── corruption_handling.json
│   │   ├── directory_handling.json
│   │   ├── duplicate_handling.json
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── prohibited_formats.json
│   │   ├── README.md
│   │   ├── recursion_limits.json
│   │   ├── size_limits.json
│   │   ├── START_HERE.md
│   │   ├── symlink_handling.json
│   │   └── TODO_FINISH_ME.md
│   ├── intake_receipts/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── intake_schemas/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── intake_failure.schema.json
│   │   ├── intake_manifest.schema.json
│   │   ├── intake_receipt.schema.json
│   │   ├── intake_rejection.schema.json
│   │   ├── intake_warning.schema.json
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── intake_warnings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── malformed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── oversized/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pending/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── processing/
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
│   ├── unsupported/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 03_IMMUTABLE_SOURCE_EXPORTS/
│   ├── chain_of_custody/
│   │   ├── BREADCRUMB.md
│   │   ├── copy_log.jsonl
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── hash_log.jsonl
│   │   ├── processing_log.jsonl
│   │   ├── README.md
│   │   ├── receipt_log.jsonl
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── corruption_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_source_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── extraction_workspaces/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── originals/
│   │   ├── _IMPORT_ID_/
│   │   │   ├── original_payload/
│   │   │   │   ├── BREADCRUMB.md
│   │   │   │   ├── FILE_TREE.md
│   │   │   │   ├── FILE_TREE.txt
│   │   │   │   ├── README.md
│   │   │   │   ├── START_HERE.md
│   │   │   │   └── TODO_FINISH_ME.md
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── CHANGELOG.md
│   │   │   ├── CHECKLIST.md
│   │   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   │   ├── detected_format.json
│   │   │   ├── detected_provider.json
│   │   │   ├── DO_NOT_MODIFY.md
│   │   │   ├── EVIDENCE_LOG.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── HANDOFF.md
│   │   │   ├── IMPLEMENTATION_PLAN.md
│   │   │   ├── import_timestamp.json
│   │   │   ├── INCIDENT_AND_ESCALATION.md
│   │   │   ├── QA_TEST_PLAN.md
│   │   │   ├── README.md
│   │   │   ├── RELEASE_GATE.md
│   │   │   ├── REQUIREMENTS.md
│   │   │   ├── source_hashes.sha256
│   │   │   ├── source_manifest.json
│   │   │   ├── source_metadata.json
│   │   │   ├── source_tree.txt
│   │   │   ├── START_HERE.md
│   │   │   ├── TODO_FINISH_ME.md
│   │   │   └── WORKFLOW.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── safe_working_copies/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_hash_index/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── ORIGINALS_ARE_NEVER_MODIFIED.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 04_IMPORT_ORCHESTRATION/
│   ├── archive_extraction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── encoding_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── file_enumeration/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── format_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_deduplication/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_history/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_jobs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_orchestrator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_planner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_queue/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_resume/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_rollback/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_schemas/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_state/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_validation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_import_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── partial_import_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_inventory/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── version_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 05_PROVIDER_IMPORTERS/
│   ├── chatgpt/
│   │   ├── account_metadata_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── attachment_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── branch_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── citation_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_block_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── compatibility/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── content_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export_versions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── fixtures/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── format_detection/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── identifier_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed_export_handling/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── message_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── metadata_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tests/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── timestamp_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── claude/
│   │   ├── attachment_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_block_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── compatibility/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── content_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export_versions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── fixtures/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── format_detection/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── identifier_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed_export_handling/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── message_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── metadata_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tests/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── timestamp_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── community_importers/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── custom_mapping_profiles/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── disabled_importers/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── experimental_importers/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── future_providers/
│   │   ├── provider_A/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_B/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_C/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_D/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_E/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_F/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_G/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_H/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_I/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_J/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_K/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_L/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── gemini/
│   │   ├── attachment_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── compatibility/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── content_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export_versions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── fixtures/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── format_detection/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── identifier_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed_export_handling/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── message_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── metadata_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tests/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── timestamp_parser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── generic_csv/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_html/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_json/
│   │   ├── field_mapping/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── fixtures/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── mapping_profiles/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── schema_discovery/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── structural_inference/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tests/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── generic_jsonl/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_markdown/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_text/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── shared_importer_contract/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── importer_registry.json
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── PROVIDER_IMPORTER_CONTRACT.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 06_FORMAT_AND_VERSION_COMPATIBILITY/
│   ├── compatibility_matrix/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── compatibility_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── compatibility_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── current_formats/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deprecated_formats/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── format_diff_engine/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── format_regression_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── format_signatures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── historical_formats/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── partially_supported_formats/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_fingerprints/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── schema_fingerprints/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unknown_formats/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── format_registry.json
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   ├── version_registry.json
│   └── WORKFLOW.md
├── 07_NORMALIZATION_PIPELINE/
│   ├── attachment_reference_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── branch_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── citation_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── identifier_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── link_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── loss_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── markdown_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── metadata_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_diff/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_orchestrator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_validation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── ordering_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── parent_child_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_field_mapping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_metadata_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rejected_normalizations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── role_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_record_ingestion/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── speaker_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── timestamp_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── timezone_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── title_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unknown_field_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── whitespace_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── NORMALIZATION_CONTRACT.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 08_CANONICAL_DATA_MODEL/
│   ├── backwards_compatibility/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── constraints/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── enumerations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migrations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── model_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── models/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── relationships/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── validators/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── versioning/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment.schema.json
│   ├── backup_manifest.schema.json
│   ├── bookmark.schema.json
│   ├── BREADCRUMB.md
│   ├── CANONICAL_FORMAT_VERSION
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── citation.schema.json
│   ├── code_block.schema.json
│   ├── collection.schema.json
│   ├── conversation.schema.json
│   ├── conversation_branch.schema.json
│   ├── DATA_MODEL_TRUTH.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── export_profile.schema.json
│   ├── favorite.schema.json
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── filter.schema.json
│   ├── folder.schema.json
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── import.schema.json
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── integrity_record.schema.json
│   ├── library.schema.json
│   ├── link.schema.json
│   ├── message.schema.json
│   ├── message_content.schema.json
│   ├── message_role.schema.json
│   ├── note.schema.json
│   ├── provenance.schema.json
│   ├── provider.schema.json
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── saved_search.schema.json
│   ├── search_query.schema.json
│   ├── source_reference.schema.json
│   ├── START_HERE.md
│   ├── tag.schema.json
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 09_LIBRARY_STORAGE/
│   ├── atomic_operations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── corruption_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── corruption_repair/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database/
│   │   ├── constraints/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── indexes/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── integrity_checks/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── migration_history/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── migration_verification/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── migrations/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── optimization/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── repair/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── schemas/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tables/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── triggers/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── views/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── extracted_content_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── history_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── integrity_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── metadata_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── organization_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provenance_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_state_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_store/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_abstraction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_compaction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_engine/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_transactions/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── write_ahead_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
│   ├── STORAGE_BOUNDARY.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 10_SEARCH_INDEXING/
│   ├── case_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_aware_indexing/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── exact_match_indexing/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── full_text_index/
│   │   ├── all_messages/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── assistant_messages/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── attachment_names/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_blocks/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation_titles/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── links/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── notes/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tags/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── user_messages/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── incremental_indexing/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── index_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── index_rebuild/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── index_repair/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── index_versioning/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_orchestrator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_progress/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_queue/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── metadata_indexes/
│   │   ├── attachments/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── collections/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── dates/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── favorites/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── folders/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── import_batches/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── models/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── roles/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tags/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── phrase_indexing/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── prefix_indexing/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── punctuation_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── stale_index_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── stemming/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tokenization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unicode_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
│   ├── SEARCH_INDEX_TRUTH.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 11_QUERY_ENGINE/
│   ├── assistant_message_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── boolean_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── combined_filters/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_length_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── date_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── exact_phrase_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── exclusions/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── field_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── link_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── malformed_query_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── model_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── note_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plain_text_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── prefix_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_executor/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_explain/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_optimizer/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_parser/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_performance/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_planner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_grouping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_highlighting/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_pagination/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_ranking/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_snippets/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_sorting/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── saved_queries/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_history/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── title_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_message_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── wildcard_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 12_LIBRARY_ORGANIZATION/
│   ├── archived_conversations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── bookmarks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── collections/
│   │   ├── collection_rules/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── dynamic_collections/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── manual_collections/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── smart_collections/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── conversation_notes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── custom_titles/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── favorites/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── folders/
│   │   ├── folder_assignment/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── folder_creation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── folder_delete/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── folder_move/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── folder_rename/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── nested_folders/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── hidden_conversations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── manual_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_notes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── organization_history/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── organization_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pinned_conversations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recently_imported/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recently_viewed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── saved_filters/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── saved_searches/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tags/
│   │   ├── tag_assignment/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tag_creation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tag_delete/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tag_merge/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tag_removal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tag_rename/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tag_statistics/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── undo_redo/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 13_CONVERSATION_IDENTITY_AND_DEDUPLICATION/
│   ├── attachment_identity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── branch_identity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── changed_conversation_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── collision_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_fingerprint/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_fingerprint/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_review_queue/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── exact_duplicate_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── identity_engine/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── identity_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── identity_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── merge_execution/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── merge_history/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── merge_planning/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── merge_rollback/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_fingerprint/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── overlapping_export_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── partial_duplicate_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_identity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rejected_matches/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── repeated_export_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_identifier_matching/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 14_MESSAGE_CONTENT_PROCESSING/
│   ├── blockquotes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── citations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_blocks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_block_parser/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_rendering_model/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── embedded_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── headings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── inline_code/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── links/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── lists/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── markdown/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── mathematical_notation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_parser/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plain_text/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── structured_data/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tables/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unsupported_content/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 15_CODE_AND_TECHNICAL_CONTENT/
│   ├── code_block_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_block_index/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_block_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_block_viewer/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_copy/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── command_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── configuration_fragment_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_code_inventory/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diff_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── fenced_code_parser/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── filename_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── filesystem_path_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── inline_code_parser/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── language_hint_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── log_fragment_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── stack_trace_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── technical_content_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── technical_content_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 16_LINKS_CITATIONS_AND_REFERENCES/
│   ├── broken_reference_marking/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── citation_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── citation_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_reference_map/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── cross_message_references/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── domain_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_link_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── file_reference_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── link_inventory/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── reference_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── reference_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── url_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── url_index/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── url_normalization/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 17_ATTACHMENTS_AND_EMBEDDED_FILES/
│   ├── attachment_corruption_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_deduplication/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_hashing/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_missing_state/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_open/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_preview/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_registry/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_storage/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_type_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── orphan_attachment_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_attachment_references/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unreferenced_attachment_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 18_METADATA_AND_STATISTICS/
│   ├── attachment_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── collection_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── library_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── metadata_engine/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── role_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── statistics_cache/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── statistics_rebuild/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── statistics_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── temporal_statistics/
│   │   ├── activity_timeline/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversations_by_day/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversations_by_month/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversations_by_week/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── messages_by_day/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 19_CONVERSATION_VIEW_MODEL/
│   ├── attachment_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── bookmark_selection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── branch_navigation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── citation_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── collapsed_messages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_loader/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_navigation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_view_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── copy_selection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expanded_messages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_selection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── link_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_anchor/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_navigation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_role_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_selection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── metadata_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── multi_message_selection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── note_selection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_result_jump/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── timestamp_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 20_DESKTOP_APPLICATION/
│   ├── accessibility/
│   │   ├── focus_management/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── high_contrast/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── keyboard_navigation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── readable_errors/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── reduced_motion/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── scalable_text/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── screen_reader_labels/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── application_shell/
│   │   ├── background_activity/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── error_area/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── first_run/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── library_create/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── library_open/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── main_window/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── navigation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── notification_area/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── shutdown/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── startup/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── status_bar/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── clipboard/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── commands/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── desktop_application_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── dialogs/
│   │   ├── backup/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── database_repair/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── delete_confirmation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── duplicate_review/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── import_source/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── migration/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── restore/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── drag_and_drop/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── ipc_contract/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── desktop_ipc_v1.schema.json
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── IPC_V1.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── keyboard_shortcuts/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── localization/
│   │   ├── date_formats/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── locales/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── message_catalog/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── number_formats/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── native_file_workflows/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── NATIVE_FILE_WORKFLOW_CONTRACT.json
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── panels/
│   │   ├── collection_list/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation_list/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation_metadata/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── date_filter/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── folder_tree/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── import_progress/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_filter/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── search_results/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tag_filter/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── recent_items/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── runtime_shell/
│   │   ├── development_host/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── dev_host.py
│   │   │   ├── dev_index.html
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── style.css
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── react_frontend/
│   │   │   ├── src/
│   │   │   │   ├── BREADCRUMB.md
│   │   │   │   ├── desktopApi.ts
│   │   │   │   ├── devBootstrap.ts
│   │   │   │   ├── developmentDesktopApi.ts
│   │   │   │   ├── FILE_TREE.md
│   │   │   │   ├── FILE_TREE.txt
│   │   │   │   ├── foundryApp.ts
│   │   │   │   ├── README.md
│   │   │   │   ├── START_HERE.md
│   │   │   │   └── TODO_FINISH_ME.md
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── dev_tsconfig.json
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tauri_native_shell/
│   │   │   ├── src/
│   │   │   │   ├── App.tsx
│   │   │   │   ├── BREADCRUMB.md
│   │   │   │   ├── desktopBridge.ts
│   │   │   │   ├── FILE_TREE.md
│   │   │   │   ├── FILE_TREE.txt
│   │   │   │   ├── main.tsx
│   │   │   │   ├── README.md
│   │   │   │   ├── START_HERE.md
│   │   │   │   └── TODO_FINISH_ME.md
│   │   │   ├── src-tauri/
│   │   │   │   ├── binaries/
│   │   │   │   │   ├── BREADCRUMB.md
│   │   │   │   │   ├── FILE_TREE.md
│   │   │   │   │   ├── FILE_TREE.txt
│   │   │   │   │   ├── README.md
│   │   │   │   │   ├── START_HERE.md
│   │   │   │   │   └── TODO_FINISH_ME.md
│   │   │   │   ├── capabilities/
│   │   │   │   │   ├── BREADCRUMB.md
│   │   │   │   │   ├── FILE_TREE.md
│   │   │   │   │   ├── FILE_TREE.txt
│   │   │   │   │   ├── main.json
│   │   │   │   │   ├── README.md
│   │   │   │   │   ├── START_HERE.md
│   │   │   │   │   └── TODO_FINISH_ME.md
│   │   │   │   ├── src/
│   │   │   │   │   ├── BREADCRUMB.md
│   │   │   │   │   ├── FILE_TREE.md
│   │   │   │   │   ├── FILE_TREE.txt
│   │   │   │   │   ├── lib.rs
│   │   │   │   │   ├── main.rs
│   │   │   │   │   ├── README.md
│   │   │   │   │   ├── START_HERE.md
│   │   │   │   │   └── TODO_FINISH_ME.md
│   │   │   │   ├── BREADCRUMB.md
│   │   │   │   ├── build.rs
│   │   │   │   ├── Cargo.toml
│   │   │   │   ├── FILE_TREE.md
│   │   │   │   ├── FILE_TREE.txt
│   │   │   │   ├── README.md
│   │   │   │   ├── START_HERE.md
│   │   │   │   ├── tauri.conf.json
│   │   │   │   └── TODO_FINISH_ME.md
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── index.html
│   │   │   ├── package.json
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── TODO_FINISH_ME.md
│   │   │   ├── tsconfig.json
│   │   │   └── vite.config.ts
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── screens/
│   │   ├── about/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── attachment_browser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── backup/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── bookmarks/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_browser/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── collections/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── diagnostics/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── folders/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── import/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── library/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── search/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── settings/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── statistics/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tags/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── welcome/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── sidecar_lifecycle/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── themes/
│   │   ├── dark/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── high_contrast/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── light/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── system/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── undo_redo/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── window_state/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 21_SEARCH_INTERFACE/
│   ├── active_filter_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── advanced_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_grouping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── empty_results/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── filter_builder/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── large_result_sets/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── match_highlighting/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_grouping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_grouping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_list/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_navigation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_snippets/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_sorting/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── saved_search_manager/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_bar/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_history_view/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_interface_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_performance_feedback/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_syntax_help/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 22_IMPORT_INTERFACE/
│   ├── cancel_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── directory_picker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── drop_zone/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_preview/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── file_picker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── format_detection_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_completion/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_interface_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_options/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_preview/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_progress/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_warnings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_detection_display/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── resume_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── retry_failed_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 23_EXPORT_ENGINE/
│   ├── attachment_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_inclusion/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── collection_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── directory_layout_generation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_checksums/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_manifests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_orchestrator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_planner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_profiles/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_redaction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_selection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_validation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── filename_generation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── folder_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── formats/
│   │   ├── canonical_archive/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── csv/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── html/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── json/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── jsonl/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── markdown/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── plaintext/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── printable_document/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── full_conversation_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── library_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── metadata_inclusion/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_result_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── selected_message_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_metadata_inclusion/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── EXPORT_TRUTH.md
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
├── 24_BACKUP_AND_RESTORE/
│   ├── attachment_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_checksums/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_manifest/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_orchestrator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_restore_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_retention/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_rotation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_verification/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── damaged_backup_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── differential_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── full_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── full_restore/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── incremental_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_restore_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── library_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_to_new_machine/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── organization_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── portable_library_copy/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── restore_conflict_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── restore_orchestrator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── restore_rollback/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── restore_validation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── selective_restore/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BACKUP_FORMAT.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 25_DATA_INTEGRITY/
│   ├── attachment_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_record_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── hash_verification/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── inconsistent_record_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── integrity_scan/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── integrity_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── message_count_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── missing_record_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── organization_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── orphan_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── relationship_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── repair_planner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── repair_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── repair_rollback/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── safe_repair/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_index_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_reference_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── INTEGRITY_MODEL.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 26_PRIVACY_AND_SECURITY/
│   ├── clipboard_privacy/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diagnostic_redaction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── encryption_boundary/
│   │   ├── encrypted_backup/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── key_management/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── key_recovery/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── optional_library_encryption/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── export_redaction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── filesystem_permissions/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── local_data_boundary/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── metadata_redaction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── network_default_deny/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── no_telemetry/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── outbound_connection_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy_audit/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── secret_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── secure_deletion_boundary/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── security_audit/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── security_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── sensitive_path_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── temporary_file_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── FILESYSTEM_POLICY.md
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── LOCAL_DATA_POLICY.md
│   ├── NETWORK_POLICY.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── SECRET_HANDLING_POLICY.md
│   ├── START_HERE.md
│   ├── THREAT_MODEL.md
│   ├── TODO_FINISH_ME.md
│   ├── TRUST_BOUNDARY_MAP.md
│   ├── UPDATE_PRIVACY_POLICY.md
│   └── WORKFLOW.md
├── 27_SETTINGS_AND_CONFIGURATION/
│   ├── accessibility_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── advanced_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── appearance_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── default_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── library_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_migrations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_reset/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_validation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── viewer_settings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
│   ├── settings.schema.json
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 28_DIAGNOSTICS_AND_OBSERVABILITY/
│   ├── application_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── crash_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diagnostic_bundle_builder/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diagnostic_redaction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diagnostics_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── event_timeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── full_tracebacks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── human_readable_logging/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_metrics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── integrity_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── local_diagnostics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── log_retention/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── log_rotation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── memory_metrics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── packaging_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── parser_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── performance_metrics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_metrics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── restore_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── shutdown_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── startup_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_metrics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── structured_logging/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── DIAGNOSTICS_PRIVACY_BOUNDARY.md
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
├── 29_ERROR_AND_FAILURE_HANDLING/
│   ├── attachment_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── crash_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── error_catalog/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── error_codes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failure_evidence/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failure_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failure_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── graceful_degradation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── integrity_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── internal_errors/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── parser_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recoverable_errors/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recovery_mode/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── restore_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── safe_mode/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unrecoverable_errors/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_visible_errors/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── ERROR_MODEL.md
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
├── 30_DATABASE_MIGRATION_AND_EVOLUTION/
│   ├── compatibility_migrations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── data_transformations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── forward_migrations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_migration_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── large_library_migrations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_benchmarks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_planner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_registry/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_verification/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── post_migration_checks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pre_migration_checks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rollback_migrations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── schema_versions/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── MIGRATION_POLICY.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 31_TESTS/
│   ├── accessibility/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── adversarial/
│   │   ├── hostile_html/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── hostile_json/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── hostile_markdown/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed_archives/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malicious_filenames/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── path_traversal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── resource_exhaustion/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── symlink_escape/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── zip_bombs/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── boundary/
│   │   ├── deeply_nested_data/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── empty_exports/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── extreme_dates/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_attachments/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_code_blocks/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_conversations/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_libraries/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_messages/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed_unicode/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── maximum_path_lengths/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── corruption/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── end_to_end/
│   │   ├── backup_restore/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── computer_migration/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── damaged_library_recovery/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── empty_library/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export_conversation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── first_import/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── multi_provider_import/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── organize_library/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── repeated_import/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_repeated_import_library_behavior.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── search_large_library/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── expected_failures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── fixtures/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── golden_results/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── integration/
│   │   ├── backup_pipeline/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_asset_backup_restore.py
│   │   │   ├── test_backup_restore_fresh_library.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── desktop_sidecar/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_stdio_sidecar.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── detection_to_importer/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export_pipeline/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_canonical_roundtrip.py
│   │   │   ├── test_export_cli.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── full_pipeline/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_chatgpt_export_zip_pipeline.py
│   │   │   ├── test_first_vertical_slice.py
│   │   │   ├── test_import_to_search.py
│   │   │   ├── test_streaming_transactional_import.py
│   │   │   ├── test_vault_cli.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── importer_to_normalization/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── index_to_query/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── intake_to_detection/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normalization_to_storage/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── organization_to_storage/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_organization_survives_reimport.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── query_to_viewer/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── restore_pipeline/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_backup_cli_restore.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── storage_to_index/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── memory/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   ├── test_pass02_identity_backfill.py
│   │   └── TODO_FINISH_ME.md
│   ├── no_ai_runtime/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   ├── test_current_source_dependency_surface.py
│   │   └── TODO_FINISH_ME.md
│   ├── offline_operation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   ├── test_current_network_import_surface.py
│   │   └── TODO_FINISH_ME.md
│   ├── packaging/
│   │   ├── desktop_shell/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_desktop_shell_scaffold.py
│   │   │   ├── test_gui_development_host.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── performance/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── regression/
│   │   ├── backups/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── exports/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── migrations/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normalization/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── parser_behavior/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_formats/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── search_results/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── release/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── security/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── test_evidence/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── test_manifests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── test_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unit/
│   │   ├── attachments/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_universal_assets.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── backup/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_backup_archive.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── canonical_model/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_extraction/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── content_processing/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── conversation_view/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── deduplication/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_conversation_identity.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── desktop/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_desktop_api.py
│   │   │   ├── test_desktop_contracts.py
│   │   │   ├── test_sidecar_protocol.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── diagnostics/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_canonical_export.py
│   │   │   ├── test_canonical_import.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── format_detection/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── importers/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_chatgpt_observed_export_v1.py
│   │   │   ├── test_chatgpt_synthetic_v1.py
│   │   │   ├── test_streaming_json_array.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── indexing/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_sqlite_fts_index.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── intake/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_source_custody.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── integrity/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── links/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normalization/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── organization/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_library_organization.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── privacy/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_detection/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── queries/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_message_search.py
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── restore/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── security/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── settings/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── statistics/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── storage/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   ├── test_sqlite_storage.py
│   │   │   ├── test_sqlite_storage.py.tmp
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── usability/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 32_FIXTURES_AND_SYNTHETIC_DATA/
│   ├── attachment_samples/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── sample.csv
│   │   ├── sample.epub
│   │   ├── sample.html
│   │   ├── sample.json
│   │   ├── sample.jsonl
│   │   ├── sample.md
│   │   ├── sample.mp4
│   │   ├── sample.pdf
│   │   ├── sample.png
│   │   ├── sample.py
│   │   ├── sample.tsv
│   │   ├── sample.txt
│   │   ├── sample.wav
│   │   ├── sample.weirdbin
│   │   ├── sample.xml
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_samples/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── corrupted_samples/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_samples/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── encoding_edge_cases/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── fixture_manifests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_html_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_json_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_jsonl_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_markdown_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generic_text_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── hostile_samples/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── performance_datasets/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── synthetic_chatgpt_exports/
│   │   ├── attachment_heavy/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── branching/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── conversations.json
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_heavy/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── duplicated/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── historical_versions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_library/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── long_conversation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── minimal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── conversations.json
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── synthetic_claude_exports/
│   │   ├── attachment_heavy/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_heavy/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── duplicated/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── historical_versions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_library/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── long_conversation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── minimal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── synthetic_gemini_exports/
│   │   ├── attachment_heavy/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── code_heavy/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── duplicated/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── historical_versions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── huge_library/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── long_conversation/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── malformed/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── minimal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normal/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── timestamp_edge_cases/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unicode_edge_cases/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 33_GOLDEN_CORPUS/
│   ├── corpus_hashes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── corpus_provenance/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── corpus_validation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_attachments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_code_blocks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_conversation_counts/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_duplicate_matches/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_integrity_results/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_links/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_message_counts/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_normalized_records/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_search_results/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── expected_statistics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_version_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── CORPUS_TRUTH.md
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
├── 34_BENCHMARKS/
│   ├── attachment_loading/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── benchmark_inputs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── benchmark_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── benchmark_results/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── code_rendering_performance/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_open_time/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_size/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_write_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_detection_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── idle_memory/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_speed/
│   │   ├── benchmark_streaming_reader.py
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── PASS_02_STREAMING_READER_BENCHMARK.json
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── index_size/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── integrity_scan_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── large_library/
│   │   ├── 100k_conversations/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── 10k_conversations/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── 1k_conversations/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── million_message_scale/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── library_open_time/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── memory_usage/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_size/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── peak_memory/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── restore_speed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── result_ranking/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── scrolling_performance/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_latency/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_throughput/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── startup_time/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_overhead/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── benchmark_registry.json
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 35_EXPERIMENTS/
│   ├── abandoned/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── active/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── completed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── compression_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deduplication_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── experiment_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── experiment_template/
│   │   ├── evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── inputs/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── actual_results.json
│   │   ├── analysis.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── conclusion.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── expected_results.json
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── hypothesis.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── limitations.md
│   │   ├── procedure.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── scope.json
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── failed/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── importer_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── inconclusive/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── indexing_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interface_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── parser_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── performance_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── ranking_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── experiment_registry.json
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
├── 36_EVIDENCE_AND_AUDIT/
│   ├── audit_engine/
│   │   ├── backup_restore_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── database_integrity_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export_fidelity_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── import_accuracy_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── no_ai_runtime_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normalization_loss_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── offline_operation_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── package_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── privacy_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── project_truth_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── release_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── search_accuracy_audit/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── audit_exceptions/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── audit_findings/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── audit_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── audit_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── evidence_hashes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── evidence_index/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── evidence_manifests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── evidence_provenance/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── evidence_relationships/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── evidence_store/
│   │   ├── backup_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── duplicate_detection_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── importer_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── integrity_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── migration_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normalization_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── packaging_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── parser_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── performance_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── privacy_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── release_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── restore_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── search_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── storage_evidence/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── evidence_validation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pass_01_command_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── PASS_01_PRODUCT_TESTS.txt
│   │   ├── PASS_01_RUSSIAN_DOLL_CLOSURE.txt
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── pass_02_command_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── PASS_02_CLI_IMPORT_SEARCH.txt
│   │   ├── PASS_02_EXPORT_PROBE.txt
│   │   ├── PASS_02_NAVIGATION_REGRESSION.txt
│   │   ├── PASS_02_PRODUCT_TESTS.txt
│   │   ├── PASS_02_RUSSIAN_DOLL_PREPACKAGE.txt
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── pass_03_command_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── PASS_03_CLI_LIBRARY_ORGANIZATION.txt
│   │   ├── PASS_03_PRODUCT_TESTS.txt
│   │   ├── PASS_03_RUSSIAN_DOLL_PREPACKAGE.txt
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── pass_04_command_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── PASS_04_CLI_PORTABILITY.txt
│   │   ├── PASS_04_LARGE_RECOVERY_CAMPAIGN.txt
│   │   ├── PASS_04_PRODUCT_TESTS.txt
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── pass_05_command_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── PASS_05_CLI_ROUNDTRIP.txt
│   │   ├── PASS_05_COMPILEALL.txt
│   │   ├── PASS_05_LARGE_CANONICAL_ROUNDTRIP.txt
│   │   ├── PASS_05_PRODUCT_TESTS.txt
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── pass_06_command_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── PASS_06_PRIVATE_BOUNDARY_SCAN.txt
│   │   ├── PASS_06_PRODUCT_TESTS.txt
│   │   ├── PASS_06_REAL_EXPORT_IMPORT.txt
│   │   ├── PASS_06_REAL_EXPORT_REPEAT_IMPORT.txt
│   │   ├── PASS_06_REAL_EXPORT_SEARCH_PROBE.txt
│   │   ├── PASS_06_STORAGE_FAST_PATH.txt
│   │   ├── PRIVATE_REAL_EXPORT_STRUCTURE_PROFILE.json
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── pass_07_command_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── PASS_07_COMMON_FILE_MATRIX.json
│   │   ├── PASS_07_COMPILEALL.txt
│   │   ├── PASS_07_PRIVATE_BOUNDARY_SCAN.txt
│   │   ├── PASS_07_PRODUCT_TESTS.txt
│   │   ├── PASS_07_REAL_DUMP_VAULT_PROJECTION.txt
│   │   ├── PASS_07_VAULT_CLI.txt
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── AUDIT_STANDARD.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── EVIDENCE_STANDARD.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── PASS_01_CLOSURE_STATUS.md
│   ├── PASS_01_VERTICAL_SLICE_EVIDENCE.md
│   ├── PASS_02_CLOSURE_STATUS.md
│   ├── PASS_02_STREAMING_SEARCH_EVIDENCE.md
│   ├── PASS_03_CLOSURE_STATUS.md
│   ├── PASS_03_IDENTITY_ORGANIZATION_EVIDENCE.md
│   ├── PASS_04_CLOSURE_STATUS.md
│   ├── PASS_04_EXPORT_BACKUP_RESTORE_EVIDENCE.md
│   ├── PASS_05_CANONICAL_IMPORT_EVIDENCE.md
│   ├── PASS_05_CLOSURE_STATUS.md
│   ├── PASS_06_CLOSURE_STATUS.md
│   ├── PASS_06_REAL_CHATGPT_EXPORT_EVIDENCE.md
│   ├── PASS_07_CLOSURE_STATUS.md
│   ├── PASS_07_VAULT_ASSET_STORAGE_EVIDENCE.md
│   ├── PASS_08_DESKTOP_INTEGRATION_FOUNDATION_EVIDENCE.md
│   ├── PASS_09_5_CLOSURE_STATUS.md
│   ├── PASS_09_5_NAVIGATION_REGRESSION_ACTIVE_FULL_RUN.txt
│   ├── PASS_09_5_NAVIGATION_REGRESSION_EVIDENCE.md
│   ├── PASS_09_5_NAVIGATION_REGRESSION_IMPLEMENTATION_FULL_RUN.txt
│   ├── PASS_09_5_RETAINED_PRODUCT_REGRESSION.txt
│   ├── PASS_09_CLOSURE_STATUS.md
│   ├── PASS_09_DOCUMENTATION_HARDENING_EVIDENCE.md
│   ├── PASS_10_CLOSURE_STATUS.md
│   ├── PASS_10_GUI_DEVELOPMENT_HOST_EVIDENCE.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 37_RECOVERY_AND_ROLLBACK/
│   ├── corrupted_library_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── crash_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failed_state_capture/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── index_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_backup_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_export_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_import_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_index_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── interrupted_restore_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── post_import_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── post_migration_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pre_import_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pre_migration_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pre_repair_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recovery_points/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recovery_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recovery_verification/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rollback_execution/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rollback_plans/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── settings_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── workspace_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 38_DEVELOPER_TOOLS/
│   ├── archive_manager/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_inspector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── audit_runner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── benchmark_runner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_browser/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_integrity_checker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diagnostic_bundle_creator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_inspector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── evidence_browser/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_fixture_builder/
│   │   ├── BREADCRUMB.md
│   │   ├── chatgpt_export_probe.py
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   ├── test_chatgpt_export_probe.py
│   │   ├── TODO_FINISH_ME.md
│   │   └── USAGE.md
│   ├── fixture_generator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── forbidden_artifact_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── importer_inspector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_runner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_verifier/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── network_activity_checker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── no_ai_dependency_checker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalized_record_inspector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_builder/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── parser_inspector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy_boundary_checker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── project_tree_generator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── project_truth_checker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_format_inspector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── query_explainer/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_verifier/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_index_inspector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── snapshot_creator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── test_runner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── workspace_creator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── workspace_diff/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 39_AUTOMATION/
│   ├── automation_logs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── benchmark_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── checkpoint_manager/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── compatibility_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failure_collector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── full_verification_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── importer_test_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── long_running_benchmarks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_test_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── nightly_local_checks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── no_ai_runtime_test_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_test_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── offline_test_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── packaging_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy_test_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── regression_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── report_compiler/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── resume_manager/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_test_pipeline/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── unattended_fixture_campaigns/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 40_DOCUMENTATION/
│   ├── architecture/
│   │   ├── backup_architecture.md
│   │   ├── BREADCRUMB.md
│   │   ├── canonical_model_architecture.md
│   │   ├── deduplication_architecture.md
│   │   ├── end_to_end_data_flow.md
│   │   ├── evidence_architecture.md
│   │   ├── export_architecture.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── import_architecture.md
│   │   ├── indexing_architecture.md
│   │   ├── normalization_architecture.md
│   │   ├── organization_architecture.md
│   │   ├── packaging_architecture.md
│   │   ├── privacy_architecture.md
│   │   ├── provider_adapter_architecture.md
│   │   ├── query_architecture.md
│   │   ├── README.md
│   │   ├── recovery_architecture.md
│   │   ├── START_HERE.md
│   │   ├── storage_architecture.md
│   │   ├── system_overview.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── trust_boundaries.md
│   ├── concepts/
│   │   ├── BREADCRUMB.md
│   │   ├── canonical_conversation_model.md
│   │   ├── data_provenance.md
│   │   ├── duplicate_export_detection.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── full_text_search.md
│   │   ├── immutable_source_exports.md
│   │   ├── local_conversation_library.md
│   │   ├── lossless_normalization.md
│   │   ├── no_ai_runtime.md
│   │   ├── offline_first_operation.md
│   │   ├── provider_independent_storage.md
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── developer_manual/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diagnostic_reference/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── diagrams/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── error_catalog/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── importer_authoring_manual/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── limitation_catalog/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── operator_manual/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── schema_reference/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── screenshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_reference/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_manual/
│   │   ├── advanced_search.md
│   │   ├── attachments.md
│   │   ├── backups.md
│   │   ├── beginner_guide.md
│   │   ├── bookmarks.md
│   │   ├── BREADCRUMB.md
│   │   ├── code_browser.md
│   │   ├── collections.md
│   │   ├── creating_a_library.md
│   │   ├── exporting.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── importing_chatgpt.md
│   │   ├── importing_claude.md
│   │   ├── importing_gemini.md
│   │   ├── moving_to_another_computer.md
│   │   ├── privacy.md
│   │   ├── README.md
│   │   ├── restoring.md
│   │   ├── searching.md
│   │   ├── START_HERE.md
│   │   ├── tags_and_folders.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── troubleshooting.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── glossary.md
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
├── 41_REPORTS/
│   ├── benchmark_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── closure_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── compatibility_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── data_integrity_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_detection_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── experiment_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failure_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── migration_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── no_ai_runtime_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── normalization_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── offline_operation_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── packaging_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── performance_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── project_status/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── PASS_02_STATUS.md
│   │   ├── PASS_03_STATUS.md
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── security_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 42_PACKAGING_AND_EXPORT/
│   ├── absolute_path_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── ai_dependency_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── application_binding/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── application_icons/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── cache_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── checksums/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── clean_copy_builder/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── credential_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── database_binding/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── desktop_integration/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── development_evidence_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── documentation_binding/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── experiment_material_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── forbidden_artifact_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── generated_packages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── host_specific_data_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── importer_binding/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── internal_material_stripper/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── isolated_install_verifier/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── launcher_generation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── network_dependency_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_acceptance_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_manifest/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_no_ai_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_offline_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_planner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_privacy_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── package_smoke_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── packaging_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── private_prompt_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── python_sidecar_packaging/
│   │   ├── BREADCRUMB.md
│   │   ├── build_sidecar.py
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── SIDECAR_BUILD_CONTRACT.md
│   │   ├── sidecar_entry.py
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── rejected_packages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── reproducible_package_builder/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── runtime_dependency_collector/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── russian_doll_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_binding/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── secret_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_export_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── test_fixture_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_conversation_scanner/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── version_metadata/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── PACKAGE_BOUNDARY.md
│   ├── package_model.schema.json
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 43_CUSTOMER_DELIVERABLE_TEMPLATE/
│   ├── application/
│   │   ├── backup/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── export/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── interface/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── launchers/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── normalization/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── provider_importers/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── recovery/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── runtime/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── runtime_resources/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── search/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── storage/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── CUSTOMER_PACKAGE_MUST_NOT_CONTAIN/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── no_ai_runtime_dependencies.txt
│   │   ├── no_build_caches.txt
│   │   ├── no_credentials.txt
│   │   ├── no_experimental_material.txt
│   │   ├── no_host_paths.txt
│   │   ├── no_internal_evidence.txt
│   │   ├── no_network_runtime_dependencies.txt
│   │   ├── no_private_development_notes.txt
│   │   ├── no_private_prompts.txt
│   │   ├── no_real_user_conversation_data.txt
│   │   ├── no_russian_doll_infrastructure.txt
│   │   ├── no_secrets.txt
│   │   ├── no_test_conversation_exports.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── documentation/
│   │   ├── backup_and_restore.md
│   │   ├── beginner_guide.md
│   │   ├── BREADCRUMB.md
│   │   ├── exporting.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── importing_conversations.md
│   │   ├── organizing_conversations.md
│   │   ├── privacy_and_offline_operation.md
│   │   ├── README.md
│   │   ├── searching_your_library.md
│   │   ├── START_HERE.md
│   │   ├── support_information.md
│   │   └── TODO_FINISH_ME.md
│   ├── START_CONVERSATION_FOUNDRY/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── verification/
│   │   ├── BREADCRUMB.md
│   │   ├── checksums.sha256
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── release_manifest.json
│   │   ├── START_HERE.md
│   │   ├── supported_test_results.txt
│   │   ├── TODO_FINISH_ME.md
│   │   └── verification_instructions.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── KNOWN_LIMITATIONS.md
│   ├── LICENSE.md
│   ├── NO_AI_RUNTIME.md
│   ├── OFFLINE_OPERATION.md
│   ├── PRIVACY.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── README_FIRST.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── SUPPORTED_EXPORTS.md
│   ├── SUPPORTED_IMPORTS.md
│   ├── TODO_FINISH_ME.md
│   ├── TROUBLESHOOTING.md
│   ├── UNINSTALL.md
│   ├── VERSION
│   └── WORKFLOW.md
├── 44_RELEASE_ENGINEERING/
│   ├── approved_releases/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── backup_restore_smoke_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── checksum_generator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── clean_environment_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_smoke_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── first_import_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── first_launch_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── forbidden_content_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── isolated_install_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── no_ai_runtime_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── no_telemetry_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── offline_operation_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── privacy_boundary_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── published_releases/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rejected_releases/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_builder/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_candidates/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_closure/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_inputs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_manifest_generator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_profiles/
│   │   ├── alpha/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── beta/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── internal_development/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── release_candidate/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── research_preview/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── stable/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── release_staging/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_truth_audit/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── reproducibility_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── rollback_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_smoke_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── upgrade_test/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── compatibility_policy.md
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
│   ├── release_manifest.schema.json
│   ├── release_policy.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   ├── version_policy.md
│   └── WORKFLOW.md
├── 45_PLUGIN_AND_EXTENSION_SYSTEM/
│   ├── attachment_handler_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── community_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── disabled_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── experimental_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── export_format_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── format_parser_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── future_expansion_stubs/
│   │   ├── expansion_A/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_B/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_C/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_D/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_E/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_F/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_G/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_H/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_I/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_J/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_K/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_L/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_M/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_N/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_O/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_P/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_Q/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_R/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_S/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_T/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_U/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_V/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_W/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── expansion_X/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── metadata_extractor_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── organization_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plugin_failure_handling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plugin_isolation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plugin_loader/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plugin_registry/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plugin_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plugin_validator/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_importer_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_filter_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── statistics_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── storage_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── viewer_plugins/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── EXTENSION_BOUNDARY.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── plugin_contract.schema.json
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 46_PLATFORM_SUPPORT/
│   ├── cross_platform_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── linux/
│   │   ├── desktop_integration/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── filesystem/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── launchers/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── packaging/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── paths/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── permissions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tests/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── macos/
│   │   ├── desktop_integration/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── filesystem/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── launchers/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── packaging/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── paths/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── permissions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tests/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── platform_capabilities/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── platform_contracts/
│   │   ├── native_file_integration/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── platform_matrix.json
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── platform_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── platform_limitations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── portable_mode/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── windows/
│   │   ├── desktop_integration/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── filesystem/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── launchers/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── packaging/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── paths/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── permissions/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── tests/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 47_UPDATE_SYSTEM/
│   ├── checksum_verification/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── failed_update_recovery/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── manual_update/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── offline_update_packages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── optional_update_check/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pre_update_backup/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── signature_verification/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_checker/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_download_boundary/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_history/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_installation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_migrations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_policy/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_rollback/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_staging/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── update_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
│   ├── UPDATE_BOUNDARY.md
│   ├── update_manifest.schema.json
│   └── WORKFLOW.md
├── 48_INTERNAL_PRIVATE_DEVELOPMENT/
│   ├── competitor_research/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── customer_private_material/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── design_conversations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── discarded_approaches/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── experimental_code/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── internal_audits/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── internal_datasets/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── internal_evidence/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── internal_failure_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── internal_pass_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── market_research/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── model_outputs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── pricing_research/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── private_architecture_notes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── private_prompts/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── product_positioning_research/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── proprietary_format_notes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── proprietary_import_research/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── raw_brainstorming/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── real_world_private_test_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── release_exclusion_tests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── russian_doll_system/
│   │   ├── breadcrumb_documents/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── closure_packages/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── continuation_prompts/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── evidence_indexes/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── pass_state/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── private_scripts/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── private_templates/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── recovery_documents/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── workspace_maps/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── zero_context_truth/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── README_INTERNAL.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   ├── V4_ADOPTION.md
│   │   └── WORKFLOW.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── credentials_NEVER_STORE_HERE.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── DO_NOT_SHIP.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── PRIVATE_BOUNDARY.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 49_ARCHIVE/
│   ├── archive_manifests/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── completed_importer_versions/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── full_workspace_snapshots/
│   │   ├── future_passes/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── pass_001/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── pass_002/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── pass_003/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── historical_provider_formats/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── old_benchmarks/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── old_experiments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── old_packages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── old_releases/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── old_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── recovery_snapshots/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── superseded_database_models/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── superseded_importers/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── superseded_indexes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── superseded_normalizers/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── superseded_query_engines/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── superseded_schemas/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 50_FUTURE_RESEARCH/
│   ├── accessibility_research/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── additional_ai_provider_exports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── advanced_exact_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── alternative_index_engines/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── alternative_storage_engines/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── archival_compression/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── automatic_compatibility_repair/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── automatic_unknown_export_mapping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── billion_message_index_research/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── browser_extension_capture/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── browser_history_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── coding_agent_session_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── content_addressed_storage/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_relationship_graphs/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_timeline_reconstruction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── conversation_version_history/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── cross_provider_conversation_linking/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deterministic_auto_tagging/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deterministic_document_generation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deterministic_importer_generation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deterministic_keyword_extraction/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deterministic_schema_mapping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── deterministic_topic_rules/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── duplicate_conversation_merging/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── email_conversation_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── encrypted_portable_library/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── enterprise_offline_deployment/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── extremely_large_library_scaling/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── fuzzy_search_without_ai/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── IDE_conversation_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── importer_self_diagnostics/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── institutional_archive_mode/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── legal_discovery_export_mode/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── library_merge/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── library_split/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── live_conversation_capture/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── local_api_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── local_network_read_only_viewer/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── long_term_digital_preservation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── manual_conversation_linking/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── meeting_transcript_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── messaging_platform_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── multi_library_support/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── offline_mobile_companion/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── personal_knowledge_export/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── phonetic_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── plugin_marketplace_boundary/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── project_file_reference_mapping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── project_reconstruction_from_conversations/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── provider_format_change_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── read_only_archive_mode/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── regular_expression_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── removable_drive_libraries/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── research_corpus_export_mode/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── research_reports/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── search_query_macros/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── shared_read_only_library/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── source_file_relationship_mapping/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── static_html_archive_generation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── structured_query_language/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── terminal_session_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── typo_tolerant_search/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── universal_conversation_format_detection/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_defined_import_rules/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_defined_organization_rules/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_defined_tag_rules/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── voice_transcript_import/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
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
├── 51_PRODUCT_SOURCE/
│   ├── src/
│   │   ├── conversation_foundry/
│   │   │   ├── providers/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── BREADCRUMB.md
│   │   │   │   ├── chatgpt.py
│   │   │   │   ├── FILE_TREE.md
│   │   │   │   ├── FILE_TREE.txt
│   │   │   │   ├── README.md
│   │   │   │   ├── START_HERE.md
│   │   │   │   └── TODO_FINISH_ME.md
│   │   │   ├── __init__.py
│   │   │   ├── __main__.py
│   │   │   ├── asset_models.py
│   │   │   ├── assets.py
│   │   │   ├── backup.py
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── canonical_import.py
│   │   │   ├── cli.py
│   │   │   ├── custody.py
│   │   │   ├── desktop_api.py
│   │   │   ├── desktop_contracts.py
│   │   │   ├── errors.py
│   │   │   ├── exporting.py
│   │   │   ├── extractors.py
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── file_types.py
│   │   │   ├── hashing.py
│   │   │   ├── identity.py
│   │   │   ├── models.py
│   │   │   ├── normalization.py
│   │   │   ├── organization.py
│   │   │   ├── pipeline.py
│   │   │   ├── README.md
│   │   │   ├── search.py
│   │   │   ├── sidecar_protocol.py
│   │   │   ├── sidecar_server.py
│   │   │   ├── START_HERE.md
│   │   │   ├── storage.py
│   │   │   ├── storage_providers.py
│   │   │   ├── streaming_json.py
│   │   │   ├── TODO_FINISH_ME.md
│   │   │   ├── vault.py
│   │   │   └── vault_projection.py
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── pyproject.toml
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── README_PRODUCT_SOURCE.md
│   ├── RELEASE_GATE.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── 52_FOUNDRY_VAULT_AND_STORAGE/
│   ├── asset_identity/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── availability_states/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── cloud_connector_hooks/
│   │   ├── backblaze_b2/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── box/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── dropbox/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── google_drive/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── icloud_drive/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── onedrive/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── s3_compatible/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── webdav/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── content_extraction/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── external_local_storage/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── future_storage_providers/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── human_navigation/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── managed_storage/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── network_storage/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── removable_storage/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── storage_location_model/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── storage_policies/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── storage_provider_contract/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── vault_backup_restore/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── vault_contracts/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── vault_integrity/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── vault_migration/
│   │   ├── BREADCRUMB.md
│   │   ├── CHANGELOG.md
│   │   ├── CHECKLIST.md
│   │   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   │   ├── EVIDENCE_LOG.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── HANDOFF.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── INCIDENT_AND_ESCALATION.md
│   │   ├── QA_TEST_PLAN.md
│   │   ├── README.md
│   │   ├── RELEASE_GATE.md
│   │   ├── REQUIREMENTS.md
│   │   ├── START_HERE.md
│   │   ├── TODO_FINISH_ME.md
│   │   └── WORKFLOW.md
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── EVIDENCE_LOG.md
│   ├── FILE_CAPABILITY_MATRIX.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── HANDOFF.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── INCIDENT_AND_ESCALATION.md
│   ├── QA_TEST_PLAN.md
│   ├── README.md
│   ├── RELEASE_GATE.md
│   ├── REMOTE_STORAGE_BOUNDARY.md
│   ├── REQUIREMENTS.md
│   ├── START_HERE.md
│   ├── STORAGE_PROVIDER_CONTRACT.md
│   ├── TODO_FINISH_ME.md
│   ├── VAULT_ARCHITECTURE.md
│   ├── VAULT_LAYOUT.md
│   └── WORKFLOW.md
├── tools/
│   ├── bootstrap_conversation_foundry.py
│   ├── BREADCRUMB.md
│   ├── CHANGELOG.md
│   ├── CHECKLIST.md
│   ├── DESIGN_TO_DOC_ALIGNMENT.md
│   ├── documentation_audit.py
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
│   ├── russian_doll.py
│   ├── START_HERE.md
│   ├── test_navigation_integrity.py
│   ├── TODO_FINISH_ME.md
│   └── WORKFLOW.md
├── ACCEPTANCE_CRITERIA.md
├── BREADCRUMB.md
├── CHANGELOG.md
├── CHECKLIST.md
├── CLI_VERSION.md
├── CURRENT_STATUS.md
├── CUSTOMER_PACKAGE_BOUNDARY.md
├── DATA_PORTABILITY_POLICY.md
├── DESIGN_TO_DOC_ALIGNMENT.md
├── DOCUMENTATION_DISCIPLINE.md
├── EVIDENCE_LOG.md
├── FAIL_CLOSED_POLICY.md
├── FILE_TREE.md
├── FILE_TREE.txt
├── HANDOFF.md
├── IMPLEMENTATION_PLAN.md
├── INCIDENT_AND_ESCALATION.md
├── INTERNAL_MATERIAL_DO_NOT_SHIP.md
├── KNOWN_LIMITATIONS.md
├── LICENSE.md
├── LOCAL_ONLY_DEFAULT_POLICY.md
├── MASTER_INDEX.md
├── NO_AI_RUNTIME_POLICY.md
├── OFFLINE_FIRST_POLICY.md
├── PRIVACY_MODEL.md
├── PRODUCT_DEFINITION.md
├── PROJECT_TRUTH.md
├── PROJECT_VISION.md
├── PROPAGATION_MANIFEST.md
├── QA_TEST_PLAN.md
├── README.md
├── RELEASE_GATE.md
├── REQUIREMENTS.md
├── ROADMAP.md
├── russian_doll_config.json
├── RUSSIAN_DOLL_READ_ME.md
├── SOURCE_EXPORT_IMMUTABILITY_POLICY.md
├── START_HERE.md
├── STATUS_DASHBOARD.md
├── SUPPORT_MATRIX.md
├── SYSTEM_BOUNDARIES.md
├── THIRD_PARTY_LICENSES.md
├── TODO_FINISH_ME.md
├── USER_DATA_OWNERSHIP_POLICY.md
├── VERSION
└── WORKFLOW.md
```
<!-- END_SCOPED_TREE -->
