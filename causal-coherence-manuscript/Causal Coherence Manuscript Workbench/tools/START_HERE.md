# START_HERE - Workbench Tools

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: FINISH ME! THIS FOLDER IS NOT PRODUCTION READY.

Folder class: `B`
Folder path: `tools`

Purpose:
Local automation tools for Russian Doll verification and page chunk generation.

System version: `3.0.0`

Propagation contract:
- Project digest: `6a74efb2b7c38fa9a4a37009fb47e5e3d8db0e6c8f104e7095f25d084f8388a4`
- Folder subtree digest: `6d2a7723b63fcbf2c4add33a61679140927f730b96ccc26fd4e5bff9273745ba`
- Propagated at UTC: `2026-06-16T01:32:28Z`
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
3. every folder opened must update its russian-doll chain docs
4. continue downward and repeat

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
- `tools`

<!-- BEGIN_SCOPED_TREE -->
```text
tools/
├── BREADCRUMB.md
├── build_page_chunks.py
├── CHANGELOG.md
├── CHECKLIST.md
├── DESIGN_TO_DOC_ALIGNMENT.md
├── EVIDENCE_LOG.md
├── FILE_TREE.md
├── FILE_TREE.txt
├── fill_navigation_docs.py
├── HANDOFF.md
├── IMPLEMENTATION_PLAN.md
├── INCIDENT_AND_ESCALATION.md
├── MASTER_INDEX.md
├── QA_TEST_PLAN.md
├── README.md
├── RELEASE_GATE.md
├── REQUIREMENTS.md
├── russian_doll.py
├── START_HERE.md
├── STATUS_DASHBOARD.md
├── TODO_FINISH_ME.md
└── WORKFLOW.md
```
<!-- END_SCOPED_TREE -->
