# STARTUP_TRUTH_REPORT_VERSION_6

Generated: 2026-05-02
Trigger: build-package

## Verdict

Version 6 is a runnable scaffold/control-center base. It is not a fully configured live-ops system until real paths, credentials, and remote targets are added and self-checks pass in the target environment.

## What Is Real

- FastAPI app structure exists.
- Login/session UI exists.
- Visible memory files exist.
- Tool registry exists.
- Self-checks exist.
- Import scan exists with allowed-path enforcement.
- Terminal/operator mode exists with approval gate and mandatory transcripts.
- Before-action snapshots are automatically created for approved non-read-only terminal commands.
- Local retrieval and state-file answering exist.
- Backup/export function exists.
- OpenAI/vector store paths exist but require configuration.

## Still Not Ready / Needs Configuration

- OpenAI operational answer requires `OPENAI_API_KEY`.
- OpenAI vector store sync requires `OPENAI_API_KEY`.
- Real project folder imports require `config/allowed_paths.yaml`.
- Remote SSH requires `memory/REMOTE_ACCESS_INDEX.md` and real SSH access.
- External services are state-file readers only unless later integrated.

## Verification Performed Before Packaging

```text
python -m compileall app  -> passed
python -m pytest -q       -> 18 passed
python app/bootstrap.py   -> passed, 64 checks passed, 0 failed, expected config warnings
generate_truth_report     -> passed
```

## Next Safe Step

Run `python app/bootstrap.py`, then open the app and run an initial import scan on an allowed project path. Add real external service credentials only through config/dropbox workflows, not by hardcoding them.
