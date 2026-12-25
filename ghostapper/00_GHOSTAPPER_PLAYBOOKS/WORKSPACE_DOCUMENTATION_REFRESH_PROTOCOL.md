# Workspace Documentation Refresh Protocol

Last updated: 2026-05-04

## Goal

Keep the full GhostApper parent folder operable by AI/humans without relying on memory.

## When To Run

Run this protocol whenever:
- folders are added/moved/removed
- RunPod connection details change
- new projects become active
- domain/deploy workflow changes
- major build/deploy pass completes

## Commands

```bash
# 1) Rebuild generated inventory docs
bash /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/scripts/rebuild_workspace_docs.sh

# 2) Review and update core control docs
# - README_START_HERE.md
# - MASTER_WORKFLOW_AND_ORGANIZATION_PLAYBOOK.md
# - CURRENT_GHOSTAPPER_FOLDER_MAP.md
# - ACTIVE_PROJECTS_INDEX.md
# - SENSITIVE_INDEX.md
```

## Canonical Control Docs

- `README_START_HERE.md`
- `00_GHOSTAPPER_PLAYBOOKS/AI_CONTROL_TOWER_FOR_GHOSTAPPER.md`
- `00_GHOSTAPPER_PLAYBOOKS/MASTER_WORKFLOW_AND_ORGANIZATION_PLAYBOOK.md`
- `00_GHOSTAPPER_PLAYBOOKS/CURRENT_GHOSTAPPER_FOLDER_MAP.md`
- `01_Projects/ACTIVE_PROJECTS_INDEX.md`
- `Sensitives/00_Index_and_Guides/SENSITIVE_INDEX.md`

## Quality Gate

A docs refresh is complete only if:
- generated docs have current timestamp
- runpod/runtime references are current
- top-level folder map matches filesystem
- active projects index matches reality
- sensitive index references latest record files
