# OPS_MANAGER_AGENT

A private single-user operations manager portal. It uses visible Markdown files as the human-readable master record, SQLite as machine metadata, and optional OpenAI API calls for reasoning.

## Deployment model (guardrail)

- Source of truth: this local repo (code + tracked config).
- Runtime/install target: RunPod pod only.
- Guardrail: use `scripts/deploy_to_pod.sh` for deploys. It syncs source-only deltas and excludes local env/venv/logs/sqlite/backups/memory/secrets to save upload bandwidth.
- Pod-side install is guarded by `scripts/pod_install_runtime.sh`, which refuses to run unless a pod marker file exists (unless explicitly overridden).
- Pod startup now rebuilds runtime state on the pod (index + vector sync) via `app/scripts/pod_runtime_rebuild.py` so local machine stays source-only.
- Pod-side source push to GitHub is guarded by `scripts/push_source_from_pod.sh` + `config/source_push_include.txt`.
- Operations record: `docs/OPS_RUNTIME_AND_CONNECTIONS.md`.
- Authenticated operator can reveal one secret value from local dropbox on `/app/secrets` without writing raw value into state files.
- New no-config flow: use `/app/life-ops` to paste plain-language notes; it auto-updates `memory/LIFE_OPS_CONTROL_PLANE.md` and `config/service_catalog.yaml`.

Deploy with:

```bash
./scripts/deploy_to_pod.sh
```

This deploy script also installs `/pre_start.sh` on the pod, so every pod start auto-runs app recovery/start.

## Browser access

- Best path: expose app port `8011` in RunPod, then open the exposed HTTP/TCP URL in your browser.
- Fallback path (no exposed app port): use SSH tunnel from your computer:

```bash
ssh -N -L 8011:127.0.0.1:8011 -p 56394 -i ~/.ssh/id_ed25519 root@103.196.86.88
```

Then browse `http://127.0.0.1:8011`.

### Easiest path (one command)

From this source folder, run:

```bash
./scripts/open_pod_app.sh
```

That starts the tunnel and opens the login page.

When done, close it with:

```bash
./scripts/close_pod_app.sh
```

## Quick start

Local quick start is for development only:

```bash
cd OPS_MANAGER_AGENT
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config/local_auth.env.example config/local_auth.env
python3 app/bootstrap.py
uvicorn app.main:app --host 0.0.0.0 --port 8011
```

Default local login is controlled by `config/local_auth.env`. Generate a password hash with:

```bash
python3 app/scripts/hash_password.py "your-password"
```

## Safety promise

This app does not pretend an integration works when it does not. Every tool has a visible capability status and every tool run returns a structured result.


## Added patch: OpenAI/retrieval/cost/terminal hardening

This build includes:
- Local retrieval over visible memory files and indexed document metadata.
- Optional OpenAI operational answers when `OPENAI_API_KEY` is configured.
- Model routing via `OPENAI_STRONG_MODEL` and `OPENAI_LIGHT_MODEL`.
- Cost logs in `memory/COST_USAGE.md` and `logs/cost/`.
- Source-required answer contract in the chat route.
- Safer terminal risk classification with mandatory transcripts, including blocked commands.
- OpenAI capability appears as `NOT_CONFIGURED` until the API key is present.

Start with:

```bash
cp config/local_auth.env.example config/local_auth.env
# edit config/local_auth.env and add OPENAI_API_KEY if you want OpenAI chat enabled
python3 app/bootstrap.py
uvicorn app.main:app --host 0.0.0.0 --port 8011
```

## Version 9 OpenAI SDK setup

Version 9 includes a visible OpenAI SDK layer.

1. Install requirements.
2. Put your API key in `config/local_auth.env` or the environment:

```text
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_LIGHT_MODEL=gpt-4o-mini
OPENAI_STRONG_MODEL=gpt-4o
```

3. Start the app.
4. Open `/app/openai-sdk`.
5. Run offline SDK inspection first.
6. If that passes, create and approve the exact approval action `OPENAI_LIVE_API_TEST`, then run the live smoke test.

The live smoke test is approval-required because it spends API credits. Raw API keys are not printed into state files or logs.
