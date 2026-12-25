# VERSION 5 RELEASE NOTES

Built: 2026-05-02

## What Version 5 Adds

Version 5 continues the no-fake-completeness repair path. It adds real visible homes and real working code for several items that were previously only partially represented.

## Implemented

1. Editable visible state files
   - `/app/state` can now save existing `memory/*.md` files.
   - The save path uses `write_state_file` and appends `LAST_ACTION_LOG.md`.
   - It blocks arbitrary new paths from that UI route.

2. Before-action snapshots
   - New tool: `create_before_action_snapshot`.
   - New UI: `/app/before-action-snapshots`.
   - Writes `memory/BEFORE_ACTION_SNAPSHOTS.md` and `logs/pre_action_snapshots/`.

3. Session closeouts
   - New tool: `write_session_closeout`.
   - New UI: `/app/session-closeouts/new`.
   - Writes `memory/SESSION_CLOSEOUTS.md`, `logs/closeouts/`, and updates `NEXT_ACTION.md`.

4. External service state readers
   - New tool file: `app/tools/external_state.py`.
   - Real READ_ONLY state-file readers now exist for:
     - RunPod
     - Porkbun DNS
     - Google Workspace email
     - Google Play
     - Billing
     - Hugging Face
     - IceDrive
   - These do not pretend to be live API integrations. They read visible Markdown state files only.

5. Remote target lookup
   - New tool: `remote_target_lookup`.
   - Reads `memory/REMOTE_ACCESS_INDEX.md` and returns source-backed access notes.
   - Does not claim SSH works unless a command is actually attempted.

6. SSH read-only command foundation
   - New tool file: `app/tools/remote.py`.
   - New UI: `/app/remote-ssh`.
   - `ssh_readonly_command` now exists as a real gated tool.
   - It refuses unrecorded targets.
   - It writes transcripts for attempted SSH commands.
   - State-changing remote commands require exact approval.

7. Training pod inspection foundation
   - New tool: `inspect_training_pod`.
   - Runs a safe read-only inspection bundle only against a recorded SSH target.
   - Updates `MODEL_TRAINING_STATE.md` with inspection evidence.

8. Deeper self-check coverage
   - Self-check now expects the new route homes.
   - Self-check verifies the added log directory.
   - Self-check refreshes the registry and code index.

9. New regression tests
   - Version 5 adds tests for:
     - SSH tool being approval-gated instead of fake-not-implemented.
     - external state readers returning source evidence.
     - unknown SSH targets being blocked/not configured.
     - snapshots and closeouts writing visible records.

## Still Not Implemented

The following remain honest NOT_IMPLEMENTED or not-live integrations:

- Live RunPod API control.
- Live Porkbun DNS API changes.
- Live Google Workspace API control.
- Live Google Play publishing/control.
- Live Lemon Squeezy or PayPal API control.
- Live Hugging Face upload/control.
- Live IceDrive sync/control.
- Scheduled background jobs.
- Automatic production restart.
- Automatic GitHub push.
- Destructive Git operations.

## Smoke Tests Run

```text
python -m compileall app
python -m pytest -q
run_self_check('version-5-build')
```

## Smoke Test Result

```text
compileall: passed
pytest: 14 passed
self-check: SUCCESS
```

## Not Fully Runtime-Tested Here

The following still need IDE/container/browser testing:

- Browser login flow.
- Docker startup.
- RunPod port exposure.
- Live OpenAI API call with your key.
- Live OpenAI vector store sync.
- Real SSH into a RunPod pod.
- Mounted persistent volume behavior.

## Version 5 Truth

This is a stronger control-center baseline. It still does not fake missing service integrations. The main improvement is that snapshots, closeouts, external state reading, and gated SSH now have real code paths, UI homes, registry entries, and tests.
