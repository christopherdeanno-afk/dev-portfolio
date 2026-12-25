# GIT_REALITY_MAP

Last updated: 2026-05-02

## Repo

Path: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT
Remote: set at push time on pod via scripts/push_source_from_pod.sh
Current branch: main (target)
Default branch: main (target)
GitHub URL: set when you provide repo URL

## Current Reality

- Local folder is source-of-truth.
- Deployment to pod is done by scripts/deploy_to_pod.sh.
- Pod can authenticate to GitHub via forwarded local SSH key (`ssh -A`) without copying private key to pod.
- Pod push script stages source-only allowlist from config/source_push_include.txt.
- Secret files excluded from GitHub:
  - config/local_auth.env
  - human_secrets_dropbox/

## Plain-English Summary

Use pod-side source-only push flow. Do not copy raw secrets into tracked files.

## Next Safe Git Action

Run playbook/update_github_repo.md once repo URL is confirmed.

## Do Not Run Without Approval

- git reset --hard
- git clean -fd
- force push
- branch deletion
