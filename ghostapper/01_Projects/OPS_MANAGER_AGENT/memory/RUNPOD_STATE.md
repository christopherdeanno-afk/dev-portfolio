# RUNPOD_STATE

Last updated: 2026-05-02

## Pod identity

- Pod name: `Manager_App`
- Pod ID: `lj0rb5vyfiuq2w`
- Runtime path: `/root/OPS_MANAGER_AGENT`
- Runtime app port: `8011`

## Access routes

- SSH proxy target: `lj0rb5vyfiuq2w-64411eed@ssh.runpod.io` (requires PTY for interactive use)
- Direct TCP SSH target: `root@103.196.86.88` on port `56394`
- Web terminal: available in RunPod UI

## Health and runtime

- Health endpoint (inside pod): `http://127.0.0.1:8011/health`
- Expected health JSON: `{"status":"ok","app":"OPS_MANAGER_AGENT"}`
- Uvicorn command:
  - `.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8011`

## Auto-recovery

- Pod startup script `/start.sh` executes `/pre_start.sh` when present.
- `/pre_start.sh` is installed by `scripts/deploy_to_pod.sh`.
- Hook launches `scripts/pod_install_runtime.sh` and restarts the app.
- Hook log path: `/var/log/ops_manager_autorecover.log`

## Deployment model

- Local folder is source-of-truth.
- Pod is runtime/install target.
- Deploy command from local folder: `./scripts/deploy_to_pod.sh`
- Sync excludes: `config/pod_sync_excludes.txt`
