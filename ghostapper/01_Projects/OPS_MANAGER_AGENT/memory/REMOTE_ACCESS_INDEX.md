# REMOTE_ACCESS_INDEX

Last updated: 2026-05-02T09:20:00-04:00

## Parseable Remote Target Registry

The remote SSH tools only use targets that can be parsed from this file. Recording a target here does not prove that SSH works; it only makes the target eligible for approved/read-only attempts.

| Name | SSH Target | Port | Environment | Access Level | Status | Credential Location | Notes |
|---|---|---:|---|---|---|---|---|
| manager-app-runpod-proxy | lj0rb5vyfiuq2w-64411eed@ssh.runpod.io | 22 | TRAINING | READ_ONLY | ACTIVE | ~/.ssh/id_ed25519 | Pod name: Manager_App, pod id: lj0rb5vyfiuq2w, proxy SSH route |
| manager-app-direct-tcp | root@103.196.86.88 | 56394 | TRAINING | READ_ONLY | ACTIVE | ~/.ssh/id_ed25519 | Direct TCP route |

Accepted environment labels: PRODUCTION, STAGING, TEST, TRAINING, EXPERIMENT, OLD, DEAD, UNKNOWN.

Accepted status labels: ACTIVE, READ_ONLY, NOT_CONFIGURED, DISABLED, OLD, DEAD, UNKNOWN.
