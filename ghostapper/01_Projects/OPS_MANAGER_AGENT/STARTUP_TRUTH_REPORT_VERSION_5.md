# STARTUP TRUTH REPORT VERSION 5

## Current Truth

OPS_MANAGER_AGENT Version 5 is a runnable FastAPI control-center foundation with visible memory files, update packets, local indexing, OpenAI Responses API support, approval-gated terminal mode, snapshots, closeouts, external state readers, and a first SSH read-only foundation.

## What Is Real

- FastAPI app structure.
- Login/session auth structure.
- Visible memory files.
- State file viewer/editor for existing memory Markdown files.
- Update packet intake.
- Import scan.
- Local metadata indexing.
- OpenAI Responses API integration when `OPENAI_API_KEY` is configured.
- Optional OpenAI vector store sync when configured.
- SQLite-backed approval workflow.
- Approval-gated local terminal runner.
- Before-action snapshot writer.
- Session closeout writer.
- Visible backup/export function.
- External service state-file readers.
- Remote SSH read-only foundation for recorded targets.
- Training pod inspection foundation for recorded SSH targets.
- Self-check and registry refresh.

## What Is Not Yet Live

- No live RunPod API automation.
- No live DNS changes.
- No live billing changes.
- No live Google Play publishing.
- No live Hugging Face upload.
- No live IceDrive sync.
- No automatic production restart.
- No automatic GitHub push.
- No destructive operations.

## Configuration Needed

Put real values in `config/local_auth.env` or environment variables:

```env
OPENAI_API_KEY=
OPS_MANAGER_ROOT=/workspace/OPS_MANAGER_AGENT
OPS_MANAGER_USERNAME=admin
OPS_MANAGER_PASSWORD_HASH=
SESSION_SECRET=
APP_BASE_URL=
OPENAI_STRONG_MODEL=gpt-4o
OPENAI_LIGHT_MODEL=gpt-4o-mini
```

Use `python app/scripts/hash_password.py` to generate the password hash.

## Next Safe Step

Run the app in the IDE/container, log in through the browser, run self-check, then import the real project folder.
