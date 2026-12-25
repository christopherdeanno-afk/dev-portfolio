# RunPod Operation Checklist

Last updated: 2026-05-04

## Pre-flight

1. Confirm local project path.
2. Open RunPod `Connect` panel and capture current SSH host/port.
3. Confirm proxy SSH command and exposed HTTP services.
4. Confirm repo clean or intentionally dirty.
5. Confirm sensitive files are excluded from sync/push.
6. If connection details changed, write/update a record in `Sensitives/01_RunPod/`.

## Execution

1. Sync local source to pod.
2. Install dependencies on pod.
3. Run lint/tests/checks on pod.
4. Run production build on pod.
5. Start service and run health checks on pod (`/healthz` where applicable).

## GitHub Push (from pod)

1. Confirm branch.
2. Review `git status`.
3. Commit with explicit message.
4. Push from pod.
5. Verify remote branch update.

## Post-flight

1. Sync pod changes back to local source-of-truth.
2. Regenerate workspace docs:
```bash
bash /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/scripts/rebuild_workspace_docs.sh
```
3. Update playbook/index docs if paths/workflow changed.
4. Capture failures and fixes in project notes.
