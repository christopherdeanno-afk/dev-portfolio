# PATCH NOTES — ChatGPT Repair 1

This patch adds real pieces on top of the scaffold:

## Added
- `app/agent/retrieval.py`
  - Retrieves sourced context from memory files and indexed document metadata.
  - Supports source-required answers.
  - Classifies question task type for model routing.

- `app/ai/openai_client.py`
  - Optional OpenAI chat answers when `OPENAI_API_KEY` is configured.
  - Strong/light model routing.
  - Token/cost visibility logs in `memory/COST_USAGE.md` and `logs/cost/`.
  - Fails as `NOT_CONFIGURED` when OpenAI is missing, not fake success.

- Enhanced `app/agent/orchestrator.py`
  - Uses capability registry for capability questions.
  - Uses local retrieval fallback.
  - Uses OpenAI only when configured.
  - Preserves the answer contract.

- Enhanced `app/tools/terminal.py`
  - Blocks chained/redirected commands unless approved.
  - Requires transcripts even for blocked commands.
  - Logs failures loudly.
  - Prevents accidental working-directory escape outside `OPS_MANAGER_ROOT`.

- Updated `app/agent/tool_registry.py`
  - Adds retrieval, OpenAI answer, and cost tracking capabilities.
  - Shows OpenAI as `NOT_CONFIGURED` until `OPENAI_API_KEY` exists.

- Updated `config/local_auth.env.example`
  - Adds `OPENAI_STRONG_MODEL` and `OPENAI_LIGHT_MODEL`.

## Verified
- `python -m compileall app` passed.
- `python -m pytest -q` passed: 4 tests.
- `python app/bootstrap.py` passed with expected warning when OpenAI API key is missing.

## Still not complete
- No real RunPod API/SSH integration yet.
- No OpenAI vector store upload/polling yet.
- No full conflict reconciliation engine yet.
- No approval database UX beyond approval ID.
- No enforced closeout workflow yet.
- No real external billing/DNS/Google/Hugging Face integrations yet.
