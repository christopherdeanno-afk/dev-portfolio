# OPS Runtime And Connections

Last updated: 2026-05-04

## Source of truth

- Local laptop folder: `/home/deanno/Desktop/GhostApper/01_Projects/OPS_MANAGER_AGENT`
- Runtime host: RunPod pod only

## Pod identity

- Pod name: `Manager_App`
- Pod ID: `lj0rb5vyfiuq2w`
- Direct TCP SSH (last verified): `103.196.86.88:53600`
- Proxy SSH: `lj0rb5vyfiuq2w-64411eed@ssh.runpod.io`
- Runtime app path in pod: `/root/OPS_MANAGER_AGENT`
- App port in pod: `8011`

Important:
- Direct TCP SSH port may rotate after pod restart.
- Re-check RunPod `Connect` panel before scripted commands.

## SSH commands

```bash
# RunPod proxy SSH
ssh lj0rb5vyfiuq2w-64411eed@ssh.runpod.io -i ~/.ssh/id_ed25519

# Direct TCP SSH (preferred for scripted ops)
ssh root@103.196.86.88 -p 53600 -i ~/.ssh/id_ed25519
```

## Browser access

- Preferred: expose pod app port `8011` in RunPod and open that exposed URL.
- Fallback tunnel:

```bash
ssh -N -L 8011:127.0.0.1:8011 -p 53600 -i ~/.ssh/id_ed25519 root@103.196.86.88
```

Then open `http://127.0.0.1:8011`.

## Deploy and auto-recovery

- Deploy command (from laptop):

```bash
./scripts/deploy_to_pod.sh
```

- Deploy sync is source-only and excludes local env/venv/logs/sqlite/backups/memory/secrets via `config/pod_sync_excludes.txt`.
- Pod boot hook file: `/pre_start.sh`
- Pod boot hook log: `/var/log/ops_manager_autorecover.log`
- On pod start, `/start.sh` executes `/pre_start.sh`, which runs `scripts/pod_install_runtime.sh`.
- `scripts/pod_install_runtime.sh` auto-starts `app/scripts/pod_runtime_rebuild.py` on each pod boot.
  - Rebuilds document index on pod from source paths.
  - Re-syncs OpenAI vector store from pod (safe file set) when key is configured.

## Secrets policy

- Local secure secrets can exist in:
  - `config/local_auth.env`
  - `human_secrets_dropbox/*.txt`
- Raw secrets are not to be committed to GitHub.

## GitHub push from pod (source only)

Script: `scripts/push_source_from_pod.sh`

Usage from laptop (agent-forwarded SSH so pod can use your key):

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
ssh -A -p 53600 -i ~/.ssh/id_ed25519 root@103.196.86.88
```

Then on pod:

```bash
cd /root/OPS_MANAGER_AGENT
export GIT_AUTHOR_NAME="Christopher Frye"
export GIT_AUTHOR_EMAIL="christopher.deanno@gmail.com"
bash scripts/push_source_from_pod.sh git@github.com:<YOUR_USER>/<YOUR_REPO>.git main
```
