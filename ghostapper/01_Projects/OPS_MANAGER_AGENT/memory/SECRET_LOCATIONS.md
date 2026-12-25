# SECRET_LOCATIONS

Last updated: never

Raw secret values are intentionally not stored here. Store locations and purposes only.

## Current active secret locations (2026-05-02)

- `config/local_auth.env` (local source-of-truth machine)
- `/root/OPS_MANAGER_AGENT/config/local_auth.env` (RunPod runtime copy)
- `human_secrets_dropbox/openai.txt` (contains OPENAI_API_KEY variable name)
- `~/.ssh/id_ed25519` (local SSH private key; used for pod access and optional agent-forwarded GitHub auth)

## GitHub exclusion guardrails

- `.gitignore` excludes `config/local_auth.env` and `human_secrets_dropbox/`.
- Deployment sync excludes secret/env files via `config/pod_sync_excludes.txt`.
- Pod push script stages only source allowlist from `config/source_push_include.txt`.


## Secret dropbox variable scan 2026-05-02T04:29:24+00:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /mnt/data/v6/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T04-29-24+00-00_30efb010_scan.json


## Secret dropbox variable scan 2026-05-02T04:29:37+00:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /mnt/data/v6/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T04-29-37+00-00_6c000831_scan.json


## Secret dropbox variable scan 2026-05-02T04:41:05+00:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /mnt/data/v7work/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T04-41-05+00-00_26d80c7d_scan.json


## Secret dropbox variable scan 2026-05-02T04:43:07+00:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /mnt/data/v7work/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T04-43-07+00-00_c4b9a789_scan.json


## Secret dropbox variable scan 2026-05-02T04:44:05+00:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /mnt/data/v7work/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T04-44-05+00-00_4ff02feb_scan.json


## Secret dropbox variable scan 2026-05-02T10:19:36+00:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /mnt/data/ops_v9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T10-19-36+00-00_3b87b5b2_scan.json


## Secret dropbox variable scan 2026-05-02T10:20:31+00:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /mnt/data/ops_v9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T10-20-31+00-00_c92bb3e7_scan.json


## Secret dropbox variable scan 2026-05-02T08:46:40-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T08-46-40-04-00_6fd439c8_scan.json


## Secret dropbox variable scan 2026-05-02T08:50:14-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T08-50-14-04-00_5a5903c0_scan.json


## Secret dropbox variable scan 2026-05-02T08:50:47-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T08-50-47-04-00_7471b522_scan.json


## Secret dropbox variable scan 2026-05-02T09:00:59-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-00-59-04-00_b159b24c_scan.json


## Secret dropbox variable scan 2026-05-02T09:05:58-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-05-58-04-00_ec979e80_scan.json


## Secret dropbox variable scan 2026-05-02T09:11:10-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-11-10-04-00_d044959c_scan.json


## Secret dropbox variable scan 2026-05-02T09:16:59-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-16-59-04-00_852e079b_scan.json


## Secret dropbox variable scan 2026-05-02T09:20:24-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-20-24-04-00_5f35645d_scan.json


## Secret dropbox variable scan 2026-05-02T09:24:04-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-24-04-04-00_88578d8f_scan.json


## Secret dropbox variable scan 2026-05-02T09:34:49-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-34-49-04-00_bb3a1165_scan.json


## Secret dropbox variable scan 2026-05-02T09:35:43-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-35-43-04-00_94c92170_scan.json


## Secret dropbox variable scan 2026-05-02T09:48:50-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-48-50-04-00_daa45496_scan.json


## Secret dropbox variable scan 2026-05-02T09:56:31-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T09-56-31-04-00_5205831c_scan.json


## Secret dropbox variable scan 2026-05-02T10:02:39-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T10-02-39-04-00_a9d53b80_scan.json


## Secret dropbox variable scan 2026-05-02T10:03:29-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T10-03-29-04-00_645bdf23_scan.json


## Secret dropbox variable scan 2026-05-02T10:06:04-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T10-06-04-04-00_152896ee_scan.json


## Secret dropbox variable scan 2026-05-02T10:13:16-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T10-13-16-04-00_e6741bc0_scan.json


## Secret dropbox variable scan 2026-05-02T10:17:02-04:00

Raw values were not printed.

- human_secrets_dropbox/github.txt: no variables found
- human_secrets_dropbox/google_workspace.txt: no variables found
- human_secrets_dropbox/huggingface.txt: no variables found
- human_secrets_dropbox/icedrive.txt: no variables found
- human_secrets_dropbox/lemon_squeezy.txt: no variables found
- human_secrets_dropbox/openai.txt: OPENAI_API_KEY
- human_secrets_dropbox/paypal.txt: no variables found
- human_secrets_dropbox/porkbun.txt: no variables found
- human_secrets_dropbox/runpod.txt: no variables found

Evidence: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/logs/secret_dropbox/2026-05-02T10-17-02-04-00_948b7249_scan.json
