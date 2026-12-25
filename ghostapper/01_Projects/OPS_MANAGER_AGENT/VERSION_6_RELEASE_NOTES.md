# VERSION 6 RELEASE NOTES

Generated: 2026-05-02

## Verdict

Version 6 is an upgrade pass over Version 5 focused on hardening truth, safety, and import/operator behavior. It is still not a fully configured live operations system because real project paths, credentials, RunPod targets, and external service access must be configured in the user's environment.

## What Changed

### Import / Scan Hardening

- Added `app/config.py`.
- Added explicit `allowed_paths` enforcement for import scans.
- Import scans now block paths outside configured allowed roots instead of roaming the filesystem.
- Import scans now save timestamped JSON evidence in `logs/import_scans/`.
- Import scans now record scan errors visibly in `UNKNOWN_ITEMS.md`.
- File classification remains conservative:
  - full-text indexed
  - metadata-only tracked
  - redacted indexed
  - summary-only indexed
  - tracked but not embedded
  - never touch

### Terminal / Operator Hardening

- Read-only local terminal commands now execute with `shell=False` when there are no shell metacharacters.
- Chained, redirected, unknown, state-changing, and dangerous commands still require exact approval.
- Approved non-read-only terminal commands automatically create a before-action snapshot before execution.
- Terminal transcripts now include `execution_mode` and `before_action_snapshot` fields.

### Truth Report

- Added `app/tools/truth_report.py`.
- Added `/app/truth-report`.
- Added `/api/truth-report`.
- Added `memory/STARTUP_TRUTH_REPORT_VERSION_6.md`.
- Added `logs/truth_reports/`.
- Truth report shows:
  - capability status counts
  - what is real
  - what is not configured/not implemented
  - approval-required tools
  - core memory file check
  - SQLite table row counts
  - next safe step

### Self-Check

- Self-check now verifies `logs/import_scans/` and `logs/truth_reports/`.
- Capability registry includes `generate_truth_report`.

### Tests

Added `app/tests/test_version6.py` covering:

- read-only terminal transcript + shell_false execution
- chained command requiring approval
- import scan blocking unallowed paths
- visible truth report generation

## Verification Performed Here

```text
python -m compileall app  -> passed
python -m pytest -q       -> 18 passed
python app/bootstrap.py   -> passed, 64 checks passed, 0 failed, expected config warnings
generate_truth_report     -> passed
```

## Still Not Complete

The following remain intentionally honest and not fake:

- Live RunPod API control
- Live Porkbun control
- Live Google Workspace / Google Play control
- Live Lemon Squeezy / PayPal control
- Live Hugging Face / IceDrive control
- Scheduled background jobs
- Full production remote command automation
- Real external credentials
- Real user project import confirmation

## Next Safe Step

Run Version 6 in the target IDE/environment, configure `config/local_auth.env`, configure `config/allowed_paths.yaml`, start the app, run self-check, and import the first real project folder.
