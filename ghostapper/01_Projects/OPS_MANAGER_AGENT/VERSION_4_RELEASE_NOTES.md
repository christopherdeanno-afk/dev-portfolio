# VERSION_4_RELEASE_NOTES

Generated: 2026-05-02

## Status

Version 4 is an upgrade pass over `OPS_MANAGER_AGENT_version_3`.

Status: runnable scaffold, improved retrieval/indexing/conflict/vector-store layer.

## What changed

### Retrieval / Lost Mode hardening

- Added richer source metadata in `app/agent/retrieval.py`.
- Added staleness/verification extraction from source files.
- Added inline secret-like redaction in retrieved snippets.
- Added index freshness reporting.
- Lost Mode/local answers now carry stronger `source`, `last_verified`, and warning fields.

### Conflict detection

- Added `app/agent/conflicts.py`.
- Detects conservative key/value conflicts across retrieved source blocks.
- Writes visible conflict reports to `memory/CONFLICTS.md`.
- Writes evidence JSON to `logs/conflicts/`.
- Updates `memory/NEXT_ACTION.md` when reconciliation is needed.
- Does not silently choose the winner.

### OpenAI vector store support

- Added `app/ai/vector_store.py`.
- Adds optional safe sync for visible memory/playbook files.
- Skips `.env`, `human_secrets_dropbox`, `local_auth.env`, large files, and non-text artifacts.
- Returns `NOT_CONFIGURED` if `OPENAI_API_KEY` is missing.
- Writes `indexes/openai_vector_store_manifest.json` when configured and run.
- Local Markdown state remains the source of truth; vector search is assistance only.

### UI/API additions

- Added `/app/vector-store` page.
- Added `/app/vector-store/sync` action.
- Added `/app/index-freshness` JSON endpoint.
- Added Vector Store link to sidebar.

### Self-check / registry

- Added vector/conflict log folders to required directories.
- Added tool registry entries for:
  - `index_freshness_report`
  - `detect_conflicts_from_blocks`
  - `openai_vector_store_status`
  - `sync_memory_to_openai_vector_store`

### Tests

Added `app/tests/test_version4.py` covering:

- source-contract retrieval
- conflict detection writing `CONFLICTS.md`
- vector store status reporting `NOT_CONFIGURED` without key
- index freshness report shape

## Verification performed here

```text
python -m compileall app  -> passed
python -m pytest -q       -> 10 passed
python app/bootstrap.py   -> passed with expected configuration warnings
```

Expected warnings may include missing `OPENAI_API_KEY` and development `SESSION_SECRET`.

## Still not complete

This version still does not implement real external-service control for:

- RunPod SSH/API operation
- Porkbun DNS API
- Google Workspace
- Google Play
- Lemon Squeezy / PayPal
- Hugging Face
- IceDrive

Those remain visible registry items and must stay `NOT_IMPLEMENTED` or `NOT_CONFIGURED` until real code/credentials/self-checks exist.

## Safest next repair pass

Version 5 should focus on either:

1. Terminal/operator hardening:
   - command allowlist execution without `shell=True` for simple read-only commands
   - before-action snapshots for approved state-changing commands
   - session closeout enforcement

or

2. Real RunPod target registry:
   - `REMOTE_ACCESS_INDEX.md` parser
   - read-only SSH target definitions
   - remote transcript capture
   - no destructive remote commands
