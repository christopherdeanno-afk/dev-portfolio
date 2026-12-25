# Next AI Session Start

Last updated: 2026-05-04

Use this exact startup sequence:

```bash
bash /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/scripts/rebuild_workspace_docs.sh
sed -n '1,200p' /home/deanno/Desktop/GhostApper/README_START_HERE.md
sed -n '1,240p' /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/AI_CONTROL_TOWER_FOR_GHOSTAPPER.md
sed -n '1,240p' /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/MASTER_WORKFLOW_AND_ORGANIZATION_PLAYBOOK.md
sed -n '1,220p' /home/deanno/Desktop/GhostApper/01_Projects/ACTIVE_PROJECTS_INDEX.md
sed -n '1,220p' /home/deanno/Desktop/GhostApper/Sensitives/00_Index_and_Guides/SENSITIVE_INDEX.md
```

If RunPod connectivity changed, update:
- `Sensitives/01_RunPod/RUNPOD__manager_app_pod__<YYYY-MM-DD>.md`
- playbook references that hardcode host/port
