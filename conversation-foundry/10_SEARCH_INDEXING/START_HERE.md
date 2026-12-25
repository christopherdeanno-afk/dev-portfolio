# START_HERE - 10 Search Indexing

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `B`
Folder path: `10_SEARCH_INDEXING`
Documentation state: `active`

Purpose:
Pass 07 active indexing boundary: existing conversation/message FTS plus separate asset filename/extracted-text FTS; no OCR, transcription, semantic embeddings, or remote indexing claim.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `3501f30e1869b49e2a0e837d6b63c5635a4e163c46f528d251797d7183f69a33`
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
- `10_SEARCH_INDEXING`

<!-- BEGIN_SCOPED_TREE -->
```text
10_SEARCH_INDEXING/
├── case_handling/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── code_aware_indexing/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── exact_match_indexing/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── full_text_index/
│   ├── all_messages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── assistant_messages/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── attachment_names/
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
│   ├── conversation_titles/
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
│   ├── notes/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tags/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── user_messages/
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
├── incremental_indexing/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── index_integrity/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── index_rebuild/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── index_repair/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── index_versioning/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── indexing_orchestrator/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── indexing_progress/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── indexing_queue/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── indexing_reports/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── indexing_tests/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── metadata_indexes/
│   ├── attachments/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── collections/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── dates/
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
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── import_batches/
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
│   ├── provider/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── roles/
│   │   ├── BREADCRUMB.md
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── tags/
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
├── normalization/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── phrase_indexing/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── prefix_indexing/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── punctuation_handling/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── stale_index_detection/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── stemming/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── tokenization/
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── unicode_handling/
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
├── SEARCH_INDEX_TRUTH.md
├── START_HERE.md
├── TODO_FINISH_ME.md
└── WORKFLOW.md
```
<!-- END_SCOPED_TREE -->
