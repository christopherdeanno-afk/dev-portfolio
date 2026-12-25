# AGENT_HOSTING_STATE

Current hosting mode: RunPod CPU pod

## Access

Agent URL: expose pod app port 8011 in RunPod UI, or use SSH tunnel to localhost:8011
Login username location: config/local_auth.env
Password reset procedure: update OPS_MANAGER_PASSWORD_HASH in config/local_auth.env and restart app
Session secret location: config/local_auth.env

## RunPod

Pod name: Manager_App
Pod ID: lj0rb5vyfiuq2w
Persistent volume path: /root/OPS_MANAGER_AGENT
Container image: unknown from current record
Exposed HTTP port: 8011
Start procedure: RunPod starts /start.sh, which runs /pre_start.sh (installed by deploy script)
Stop procedure: stop pod from RunPod UI after backup if needed
Direct SSH: ssh root@103.196.86.88 -p 56394 -i ~/.ssh/id_ed25519
Proxy SSH: ssh lj0rb5vyfiuq2w-64411eed@ssh.runpod.io -i ~/.ssh/id_ed25519

## Recovery

If login fails: check config/local_auth.env and SESSION_SECRET.
If pod is stopped: restart pod from RunPod UI.
If pod is deleted: restore from persistent volume or backup export.
If persistent volume is missing: restore from IceDrive/local backup.
If OpenAI key is missing: add OPENAI_API_KEY to config/local_auth.env or secret dropbox.

## Last Verified

Date: 2026-05-02
Verified by: SSH + health checks
Notes: health endpoint returned OK and auto-recovery hook executed successfully.
