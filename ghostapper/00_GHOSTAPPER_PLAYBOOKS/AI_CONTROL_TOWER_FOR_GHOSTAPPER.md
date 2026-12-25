# AI Control Tower For GhostApper

Last updated: 2026-05-04
Scope: `/home/deanno/Desktop/GhostApper`

## Mission

This document is the primary breadcrumb for any AI/human operator who must manage the full GhostApper parent folder with low memory burden and high operational reliability.

## Mandatory Read Order

1. `README_START_HERE.md`
2. `00_GHOSTAPPER_PLAYBOOKS/MASTER_WORKFLOW_AND_ORGANIZATION_PLAYBOOK.md`
3. `00_GHOSTAPPER_PLAYBOOKS/CURRENT_GHOSTAPPER_FOLDER_MAP.md`
4. `01_Projects/ACTIVE_PROJECTS_INDEX.md`
5. `Sensitives/00_Index_and_Guides/SENSITIVE_INDEX.md`
6. `00_GHOSTAPPER_PLAYBOOKS/AI_OPERATOR_START_HERE.md`
7. `00_GHOSTAPPER_PLAYBOOKS/GHOSTAPPER_WORKFLOW_MEMORY_SYSTEM.md`
8. `00_GHOSTAPPER_PLAYBOOKS/generated/WORKSPACE_STATS.md`
9. `00_GHOSTAPPER_PLAYBOOKS/generated/WORKSPACE_DOC_CATALOG.md`

## Hard Rules

- Local folder is source of truth: `/home/deanno/Desktop/GhostApper`.
- Build/test/push actions run on RunPod by default.
- Never put secrets outside `Sensitives/`.
- Never claim success without terminal proof (health checks/logs/exit codes).
- Any folder move/reorg requires index doc updates in the same session.

## Fast Recovery If Context Is Lost

1. Run doc regeneration:
```bash
bash /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/scripts/rebuild_workspace_docs.sh
```
2. Re-open the generated outputs under:
`00_GHOSTAPPER_PLAYBOOKS/generated/`
3. Resume from:
- `WORKSPACE_STATS.md`
- `WORKSPACE_TOP_LEVEL_TREE.md`
- `WORKSPACE_DOC_CATALOG.md`

## Operator Loop (repeatable)

1. Define mission (path, runtime, done criteria).
2. Build in short passes.
3. Verify each pass in terminal.
4. Update docs immediately.
5. Preserve breadcrumbs before ending session.

## End-Of-Session Closeout (required)

- Update any changed playbook/index docs.
- Regenerate workspace docs script output.
- Append latest runtime connection changes to sensitive records.
- Leave exact next-step note in project docs.
