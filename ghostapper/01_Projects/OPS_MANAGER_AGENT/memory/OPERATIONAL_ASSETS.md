# OPERATIONAL_ASSETS

Last updated: 2026-05-02

## Important URLs

| Asset | Environment | URL / Location | Source | Last verified | Notes |
|---|---|---|---|---|---|
| OPS manager health (inside pod) | TRAINING | http://127.0.0.1:8011/health | SSH in pod | 2026-05-02 | Returns `{"status":"ok","app":"OPS_MANAGER_AGENT"}` |
| OPS manager browser access (tunnel) | LOCAL->POD | http://127.0.0.1:8011 | SSH tunnel | 2026-05-02 | Use `ssh -N -L 8011:127.0.0.1:8011 -p 56394 -i ~/.ssh/id_ed25519 root@103.196.86.88` |
| RunPod direct SSH endpoint | TRAINING | root@103.196.86.88:56394 | User-provided pod details | 2026-05-02 | Preferred scripted admin route |
| RunPod proxy SSH endpoint | TRAINING | lj0rb5vyfiuq2w-64411eed@ssh.runpod.io | User-provided pod details | 2026-05-02 | PTY-oriented proxy route |

## Billing Assets

| Asset | Platform | Environment | ID / URL / Location | Secret? | Notes |
|---|---|---|---|---|---|

## Ad / Banner Assets

| Asset | Where used | URL / File | Owner platform | Last verified | Notes |
|---|---|---|---|---|---|

## Webhooks

| Purpose | Platform | Endpoint | Secret location | Last tested | Notes |
|---|---|---|---|---|---|

## Unknown / Needs Cleanup

- [ ] Add the public browser URL once RunPod port 8011 exposure is confirmed in UI.
