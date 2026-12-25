# AI Operator Start Here

Last updated: 2026-05-04

If you are an AI agent working in `/home/deanno/Desktop/GhostApper`:

1. Run doc regeneration first:
```bash
bash /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/scripts/rebuild_workspace_docs.sh
```
2. Read in order:
   - `00_GHOSTAPPER_PLAYBOOKS/AI_CONTROL_TOWER_FOR_GHOSTAPPER.md`
   - `00_GHOSTAPPER_PLAYBOOKS/MASTER_WORKFLOW_AND_ORGANIZATION_PLAYBOOK.md`
   - `00_GHOSTAPPER_PLAYBOOKS/CURRENT_GHOSTAPPER_FOLDER_MAP.md`
   - `01_Projects/ACTIVE_PROJECTS_INDEX.md`
   - `Sensitives/00_Index_and_Guides/SENSITIVE_INDEX.md`
3. Assume RunPod-first execution and pod-based push to GitHub.
4. Treat laptop folder as source of truth and sync pod changes back.
5. Store/retrieve secrets only from `Sensitives/`.
6. Never invent secret values; only read/write owner-provided values.
7. After any reorg/runtime change, update control docs in the same session.

Fast search commands:
```bash
find /home/deanno/Desktop/GhostApper -maxdepth 3 -type d | sort
rg -n -i "runpod|github|deploy|workflow|control tower" /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS
rg -n -i "openai|github|runpod|billing|play|dns" /home/deanno/Desktop/GhostApper/Sensitives
```
