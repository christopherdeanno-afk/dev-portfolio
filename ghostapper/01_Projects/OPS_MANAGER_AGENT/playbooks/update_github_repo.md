# update_github_repo

Status: ACTIVE operational playbook

## Purpose

Push source code from the RunPod runtime to GitHub while keeping secrets/runtime artifacts out of the repo.

## Guardrails

- Do not push from local laptop for regular sync; push from pod to save hotspot data.
- Do not stage env/secrets/runtime artifacts.
- Use `scripts/push_source_from_pod.sh`, which stages only `config/source_push_include.txt`.

## Steps

1. Start local SSH agent and load your key:

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519
```

2. Open agent-forwarded SSH session to pod:

```bash
ssh -A -p 56394 -i ~/.ssh/id_ed25519 root@103.196.86.88
```

3. On pod, set git identity and push source-only:

```bash
cd /root/OPS_MANAGER_AGENT
export GIT_AUTHOR_NAME="Christopher Frye"
export GIT_AUTHOR_EMAIL="christopher.deanno@gmail.com"
bash scripts/push_source_from_pod.sh git@github.com:<YOUR_USER>/<YOUR_REPO>.git main
```

## Validation

- `git status` should be clean after push.
- GitHub repo should show source/docs changes only.
- `config/local_auth.env` and `human_secrets_dropbox/` must not appear in commit diff.
