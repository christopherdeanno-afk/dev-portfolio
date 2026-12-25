# OPS_MANAGER_AGENT Version 3 Release Notes

Built from `ops_manager_agent_build_repair1.zip`.

## Implemented in Version 3

1. Replaced the OpenAI Chat Completions path with the OpenAI Responses API path.
   - Code: `app/ai/openai_client.py`
   - The agent now calls `client.responses.create(...)` when `OPENAI_API_KEY` is configured.
   - Cost logging and model routing remain in place.

2. Added a real approval database workflow.
   - Code: `app/tools/approvals.py`
   - UI: `/app/approvals`
   - SQLite table used: `approvals`
   - Operator Mode no longer treats any random approval ID as enough.
   - Approval must exist, be `APPROVED`, not expired, and match the exact command preview.

3. Hardened Operator Mode.
   - Code: `app/tools/terminal.py`
   - Read-only commands can run without approval.
   - State-changing, dangerous, unknown, or chained commands create or require a real approval record.
   - Every blocked or executed command still saves a transcript.

4. Deepened self-checks.
   - Code: `app/tools/self_check.py`
   - Checks required memory files.
   - Checks required directory homes.
   - Checks SQLite tables.
   - Checks required UI route homes.
   - Checks `.gitignore` secret safety rules.
   - Checks active/read-only/approval-required tools have code evidence.
   - Writes timestamped reports under `logs/self_checks/`.

5. Updated the visible capability/tool registry.
   - Code: `app/agent/tool_registry.py`
   - Adds `approval_gate` as ACTIVE.
   - Updates OpenAI capability language to Responses API.

6. Added regression tests.
   - Code: `app/tests/test_core_laws.py`
   - Confirms state-changing terminal commands require approval.
   - Confirms the OpenAI client uses Responses API instead of Chat Completions.

## Smoke Test Performed

Commands run locally inside this package:

```bash
python -m compileall app
python -m pytest -q
python - <<'PY'
from app.tools.self_check import run_self_check
print(run_self_check('version-3-final-smoke').status)
PY
```

Observed result:

```text
compileall: passed
pytest: 6 passed
self-check: SUCCESS, with warnings only for missing live configuration such as SESSION_SECRET and OPENAI_API_KEY
```

## Still Not Fully Implemented

These remain honest visible statuses, not fake integrations:

- RunPod API/SSH remote pod control
- Porkbun API control
- Google Workspace API control
- Google Play control
- Lemon Squeezy/PayPal API control
- Hugging Face API control
- IceDrive API control
- OpenAI vector store/file-search indexing
- Full conflict reconciliation engine
- Hard closeout enforcement for every browser session

## Next Best Upgrade

The next best upgrade is OpenAI vector store/file-search support plus a real source-citation answer object. The local retrieval layer is useful, but vector store integration is still not wired.
