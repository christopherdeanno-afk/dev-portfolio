# GhostApper Start Here

Last updated: 2026-05-04

If you feel lost, start with these files in order:

1. `00_GHOSTAPPER_PLAYBOOKS/AI_CONTROL_TOWER_FOR_GHOSTAPPER.md`
2. `00_GHOSTAPPER_PLAYBOOKS/MASTER_WORKFLOW_AND_ORGANIZATION_PLAYBOOK.md`
3. `00_GHOSTAPPER_PLAYBOOKS/CURRENT_GHOSTAPPER_FOLDER_MAP.md`
4. `01_Projects/ACTIVE_PROJECTS_INDEX.md`
5. `Sensitives/00_Index_and_Guides/SENSITIVE_INDEX.md`
6. `00_GHOSTAPPER_PLAYBOOKS/generated/WORKSPACE_STATS.md`

## Core workflow rule

- Local laptop folder is source of truth.
- Build/test/push work is done from RunPod pods by default.
- GitHub push happens from pod unless owner explicitly overrides.
- No success claims without terminal proof.

## One-command context rebuild

```bash
bash /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/scripts/rebuild_workspace_docs.sh
```

## Quick search commands

```bash
# list top-level folders
find /home/deanno/Desktop/GhostApper -maxdepth 1 -mindepth 1 -type d | sort

# find workflow docs
rg -n -i "workflow|runpod|github|playbook|control tower" /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS

# find secrets by provider keyword
rg -n -i "runpod|github|openai|play|billing|dns" /home/deanno/Desktop/GhostApper/Sensitives
```
