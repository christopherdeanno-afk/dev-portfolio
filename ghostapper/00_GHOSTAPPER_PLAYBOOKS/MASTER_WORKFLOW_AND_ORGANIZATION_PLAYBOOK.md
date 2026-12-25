# GhostApper Master Workflow And Organization Playbook

Last updated: 2026-05-04
Owner: Christopher "Deanno" Frye
Android developer account name: Ghost Apper

## Purpose

This is the master operating playbook for humans and AI agents working inside:
`/home/deanno/Desktop/GhostApper`

This playbook is designed for reliability and memory support.

## Non-Negotiable Rules

1. Local source of truth is always the laptop folder under `/home/deanno/Desktop/GhostApper`.
2. All build/test/push work is executed from RunPod by default.
3. GitHub pushes happen from the pod, not from laptop, unless owner explicitly overrides.
4. Every code change must be built and tested before push.
5. Secrets must be stored only in `Sensitives/` and never committed to Git.
6. Never rename/move existing project folders without updating index docs in `00_GHOSTAPPER_PLAYBOOKS`.
7. If terminal proof is missing, the change is not done.

## Current RunPod Runtime (Manager App Pod)

As of 2026-05-04, active reference:
- Pod name: `Manager_App`
- Pod ID: `lj0rb5vyfiuq2w`
- Direct SSH host: `103.196.86.88`
- Direct SSH port (last verified): `53600`
- Proxy SSH user: `lj0rb5vyfiuq2w-64411eed@ssh.runpod.io`
- Runtime reference doc:
  `/home/deanno/Desktop/GhostApper/01_Projects/OPS_MANAGER_AGENT/docs/OPS_RUNTIME_AND_CONNECTIONS.md`

Important:
- Direct TCP SSH port can rotate after pod restarts.
- Always re-check the RunPod `Connect` panel before scripted operations.

## Canonical Active Projects (Current)

- Ops Manager app:
  `/home/deanno/Desktop/GhostApper/01_Projects/OPS_MANAGER_AGENT`
- Android calculator app:
  `/home/deanno/Desktop/GhostApper/01_Projects/android_calculator_ai_powered`
- Website project:
  `/home/deanno/Desktop/GhostApper/Website_for_GhostApper/app-landing-site`

## Standard Project Workflow (AI + Human)

### Step 1: Confirm target project path (local)

Example:
`/home/deanno/Desktop/GhostApper/Website_for_GhostApper/app-landing-site`

### Step 2: Confirm live pod connection details

Check in RunPod `Connect` panel:
- direct SSH host/port
- proxy SSH command
- exposed HTTP services

Then record changes in:
`Sensitives/01_RunPod/RUNPOD__manager_app_pod__<YYYY-MM-DD>.md`

### Step 3: Sync source from local to pod

Example pattern:
```bash
rsync -az --delete \
  --exclude '.git' --exclude 'node_modules' --exclude '.venv' --exclude '.astro' \
  -e 'ssh -i ~/.ssh/id_ed25519 -p <SSH_PORT>' \
  /home/deanno/Desktop/GhostApper/<PROJECT_PATH>/ \
  root@103.196.86.88:/root/GhostApper/<PROJECT_NAME>/
```

### Step 4: Build and test on pod

Example pattern:
```bash
ssh -i ~/.ssh/id_ed25519 -p <SSH_PORT> root@103.196.86.88 '
  cd /root/GhostApper/<PROJECT_NAME>
  <install command>
  <test command>
  <build command>
'
```

### Step 5: Commit and push from pod

Use agent-forwarded SSH when possible:
```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
ssh -A -i ~/.ssh/id_ed25519 -p <SSH_PORT> root@103.196.86.88
```

Then on pod:
```bash
cd /root/GhostApper/<PROJECT_NAME>
git add -A
git commit -m "<message>"
git push origin <branch>
```

### Step 6: Sync pod result back to local source-of-truth

Even if push succeeded, sync pod working copy back to local:
```bash
rsync -az --delete \
  --exclude '.git' --exclude 'node_modules' --exclude '.venv' --exclude '.astro' \
  -e 'ssh -i ~/.ssh/id_ed25519 -p <SSH_PORT>' \
  root@103.196.86.88:/root/GhostApper/<PROJECT_NAME>/ \
  /home/deanno/Desktop/GhostApper/<PROJECT_PATH>/
```

### Step 7: Regenerate workspace docs and update indices

```bash
bash /home/deanno/Desktop/GhostApper/00_GHOSTAPPER_PLAYBOOKS/scripts/rebuild_workspace_docs.sh
```

Update if needed:
- `00_GHOSTAPPER_PLAYBOOKS/CURRENT_GHOSTAPPER_FOLDER_MAP.md`
- `01_Projects/ACTIVE_PROJECTS_INDEX.md`
- `Sensitives/00_Index_and_Guides/SENSITIVE_INDEX.md`

## Folder Governance Rules

1. New projects go in `01_Projects/` unless there is a strong reason otherwise.
2. Large datasets go in `03_Data_and_Research/`.
3. Raw downloads and temporary drops go in `99_Inbox_To_Classify/`.
4. Completed/deprecated projects are moved to `90_Archive/`.
5. Anything account/credential/billing/security goes in `Sensitives/`.

## AI Agent Startup Checklist

Before changing code:
1. Read this playbook.
2. Read `AI_CONTROL_TOWER_FOR_GHOSTAPPER.md`.
3. Regenerate workspace docs.
4. Confirm exact target folder.
5. Confirm current pod connection details.
6. Execute work using pod-first workflow.
