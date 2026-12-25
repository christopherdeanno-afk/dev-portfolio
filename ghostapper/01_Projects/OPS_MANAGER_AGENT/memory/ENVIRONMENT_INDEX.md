# ENVIRONMENT_INDEX

Last updated: 2026-05-02

Records variable names, purposes, and file locations. Raw values are not printed by default.

## Primary env files

| File | Scope | Notes |
|---|---|---|
| config/local_auth.env | local source-of-truth machine | secure local env file; excluded from git |
| /root/OPS_MANAGER_AGENT/config/local_auth.env | RunPod runtime | deployed runtime env file |
| human_secrets_dropbox/openai.txt | local secret source | contains OPENAI_API_KEY entry |

## Key variables

| Variable name | Purpose | Location |
|---|---|---|
| OPENAI_API_KEY | OpenAI API access | config/local_auth.env, human_secrets_dropbox/openai.txt |
| OPS_MANAGER_PASSWORD_HASH | App login auth hash | config/local_auth.env |
| SESSION_SECRET | session signing | config/local_auth.env |
| OPENAI_STRONG_MODEL | high-impact query model routing | config/local_auth.env |
| OPENAI_LIGHT_MODEL | lower-cost query model routing | config/local_auth.env |

## GitHub safety

- `config/local_auth.env` is ignored by `.gitignore`.
- `human_secrets_dropbox/` is ignored by `.gitignore`.
- Pod deploy excludes secret/env paths via `config/pod_sync_excludes.txt`.
- Pod Git push is allowlisted by `config/source_push_include.txt`.
