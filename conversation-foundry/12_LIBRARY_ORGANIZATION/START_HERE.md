# START_HERE - 12 Library Organization

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `B`
Folder path: `12_LIBRARY_ORGANIZATION`
Documentation state: `active`

Purpose:
Active local organization area. Pass 03 verifies deterministic tags, nested folders, favorites, and persistence of organization across exact repeated imports on stable canonical conversation identity.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `c9481782a36fef2d12e925fb7874bb34d7eeeb633c631fb1ebff00ee827aa45b`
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
- `12_LIBRARY_ORGANIZATION`

<!-- BEGIN_SCOPED_TREE -->
```text
12_LIBRARY_ORGANIZATION/
├── archived_conversations/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── bookmarks/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── collections/
│   ├── collection_rules/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── dynamic_collections/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── manual_collections/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── smart_collections/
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
├── conversation_notes/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── custom_titles/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── favorites/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── folders/
│   ├── folder_assignment/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── folder_creation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── folder_delete/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── folder_move/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── folder_rename/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── nested_folders/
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
├── hidden_conversations/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── manual_metadata/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── message_notes/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── organization_history/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── organization_tests/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── pinned_conversations/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── recently_imported/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── recently_viewed/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── saved_filters/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── saved_searches/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── tags/
│   ├── tag_assignment/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_creation/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_delete/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_merge/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_removal/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tag_rename/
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
├── undo_redo/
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
