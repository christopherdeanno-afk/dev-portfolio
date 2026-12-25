# START_HERE - 20 Desktop Application Runtime Shell

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE: READ LOCAL STATUS/EVIDENCE. PLANNED SCAFFOLD, VERIFIED DEVELOPMENT BEHAVIOR, AND RELEASE CLAIMS ARE DISTINCT.

Folder class: `B`
Folder path: `20_DESKTOP_APPLICATION/runtime_shell`
Documentation state: `active`

Purpose:
Dual-host desktop runtime architecture through Pass 10: canonical React frontend plus private lightweight development host and production Tauri native host.

System version: `4.1.0`

Propagation contract:
- Project digest: `b1338e311dc7e307d5395d8e7cc811ed41650366a843651fa70dc679e2be30df`
- Folder subtree digest: `96af9c11c0237fa1567cf1c6e99a950091b33bab98444af3f88f12ddc10f061d`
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
- `20_DESKTOP_APPLICATION`
- `20_DESKTOP_APPLICATION/runtime_shell`

<!-- BEGIN_SCOPED_TREE -->
```text
runtime_shell/
├── development_host/
│   ├── BREADCRUMB.md
│   ├── dev_host.py
│   ├── dev_index.html
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   ├── style.css
│   └── TODO_FINISH_ME.md
├── react_frontend/
│   ├── src/
│   │   ├── BREADCRUMB.md
│   │   ├── desktopApi.ts
│   │   ├── devBootstrap.ts
│   │   ├── developmentDesktopApi.ts
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── foundryApp.ts
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── dev_tsconfig.json
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── README.md
│   ├── START_HERE.md
│   └── TODO_FINISH_ME.md
├── tauri_native_shell/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── BREADCRUMB.md
│   │   ├── desktopBridge.ts
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── main.tsx
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   └── TODO_FINISH_ME.md
│   ├── src-tauri/
│   │   ├── binaries/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── capabilities/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── main.json
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── src/
│   │   │   ├── BREADCRUMB.md
│   │   │   ├── FILE_TREE.md
│   │   │   ├── FILE_TREE.txt
│   │   │   ├── lib.rs
│   │   │   ├── main.rs
│   │   │   ├── README.md
│   │   │   ├── START_HERE.md
│   │   │   └── TODO_FINISH_ME.md
│   │   ├── BREADCRUMB.md
│   │   ├── build.rs
│   │   ├── Cargo.toml
│   │   ├── FILE_TREE.md
│   │   ├── FILE_TREE.txt
│   │   ├── README.md
│   │   ├── START_HERE.md
│   │   ├── tauri.conf.json
│   │   └── TODO_FINISH_ME.md
│   ├── BREADCRUMB.md
│   ├── FILE_TREE.md
│   ├── FILE_TREE.txt
│   ├── index.html
│   ├── package.json
│   ├── README.md
│   ├── START_HERE.md
│   ├── TODO_FINISH_ME.md
│   ├── tsconfig.json
│   └── vite.config.ts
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
