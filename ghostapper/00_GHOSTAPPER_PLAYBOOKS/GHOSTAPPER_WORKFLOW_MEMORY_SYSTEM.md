# GhostApper Workflow Memory System

Last updated: 2026-05-04

Purpose: repeat successful shipping loops without relying on memory.

Primary control document:
- `00_GHOSTAPPER_PLAYBOOKS/AI_CONTROL_TOWER_FOR_GHOSTAPPER.md`

## Non-negotiable loop

1. Define mission in 4 lines:
- Project path
- Runtime target (RunPod/local)
- Public port
- Definition of done

2. Builder pass (ChatGPT/Gemini):
- No placeholders
- No fake "done"
- Minimal complexity
- Must end with exact commands to run

3. Verifier pass (Codex terminal):
- Run exact commands
- Return PASS/FAIL
- If FAIL: patch and rerun

4. Log every pass in `RUN_LOG.md`:
- time
- what changed
- command run
- result
- next step

5. Ship gate (all must be true):
- `/healthz` returns 200/ok
- required routes return 200
- restart command documented
- pushed to GitHub with commit hash
- rebuild steps from zero documented

## Required artifacts per project

- `RUN_LOG.md`
- `DEPLOY_RUNBOOK.md`
- `ROLLBACK_PLAN.md`
- `LAST_KNOWN_GOOD.txt` (URL + commit + date)

## One-line operating rule

If it is not documented and verified in terminal, it is not done.
