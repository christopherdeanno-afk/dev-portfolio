# deploy_to_runpod_pod

Status: ACTIVE operational playbook

## Purpose

Deploy source-of-truth code from local workstation to the RunPod runtime without uploading heavy local artifacts.

## Guardrails

- Do not copy local `.venv`, logs, sqlite, backups, `memory/`, or local secret files.
- Do not run dependency install locally for deployment.
- Pod install/update must run through `scripts/pod_install_runtime.sh`.
- Deploy installs `/pre_start.sh` on the pod so app recovery runs automatically on pod boot.

## Command

```bash
./scripts/deploy_to_pod.sh
```

## Required environment overrides (if your pod changes)

```bash
POD_HOST=...
POD_PORT=...
POD_USER=root
POD_SSH_KEY=~/.ssh/id_ed25519
REMOTE_DIR=/root/OPS_MANAGER_AGENT
REMOTE_APP_PORT=8011
./scripts/deploy_to_pod.sh
```

## Verification

- Inside pod: `curl -s http://127.0.0.1:8011/health`
- Expect: `{"status":"ok","app":"OPS_MANAGER_AGENT"}`
- Boot hook log: `/var/log/ops_manager_autorecover.log`
