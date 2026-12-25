# VERSION 9 RELEASE NOTES

Version 9 implements the OpenAI SDK layer so the app is ready for the owner to drop in an API key and test from the UI.

## Added

- `app/ai/sdk_layer.py`
  - loads OpenAI settings from environment or `config/local_auth.env`
  - performs offline OpenAI SDK inspection without making a network call
  - checks that the installed SDK exposes `client.responses`, `client.embeddings`, `client.vector_stores`, and `client.files`
  - creates and updates `memory/OPENAI_SDK_STATE.md`
  - provides an approval-required tiny live Responses API smoke test
  - logs live-test usage and estimated cost
  - never prints raw secret values

- `/app/openai-sdk`
  - visible UI home for SDK status
  - offline SDK inspection button
  - approved live API smoke test form
  - displays latest `OPENAI_SDK_STATE.md`

- API endpoints
  - `GET /api/openai-sdk/inspect`
  - `POST /api/openai-sdk/live-test`

- Tool registry entries
  - `inspect_openai_sdk`
  - `openai_live_api_test`
  - `embeddings_smoke_check`

- Self-check updates
  - verifies SDK import/client construction
  - verifies Responses API and embeddings surfaces are present
  - treats missing API key as `NOT_CONFIGURED`, not as fake failure
  - includes `OPENAI_SDK_STATE.md` as a required visible memory file

- OpenAI client hardening
  - `run_openai_answer` now reads `OPENAI_API_KEY` from `config/local_auth.env` as well as environment variables
  - uses Responses API without forcing temperature unless `OPENAI_INCLUDE_TEMPERATURE=1`
  - improves output extraction across SDK response object shapes

- Vector-store hardening
  - reads `OPENAI_API_KEY` from `config/local_auth.env`
  - uses file-like objects with names for `upload_and_poll`
  - still treats vector store as optional assistance, not source of truth

## Requirements update

`requirements.txt` now uses:

```text
openai>=1.99.0,<3.0.0
```

This is intentionally a modern SDK range rather than a stale exact pin.

## Approval contract for live test

The live OpenAI API test spends a tiny amount of API credit and therefore requires an approval.

Exact approval action:

```text
OPENAI_LIVE_API_TEST
```

If a model override is used, the exact approval action is:

```text
OPENAI_LIVE_API_TEST:<model-name>
```

## Still not faked

- No fake RunPod API control.
- No fake Porkbun control.
- No fake Google Play control.
- No fake billing control.
- No fake Hugging Face control.
- No fake IceDrive control.
- No live OpenAI call unless API key and approval exist.

## Smoke-test status from package build

- Python compile check: passed.
- Pytest suite: passed.
- Self-check framework ran, but the packaging container has only a namespace stub at `/openai` and no installed OpenAI SDK distribution, so SDK readiness is correctly reported as not ready in this container. After `pip install -r requirements.txt`, `/app/openai-sdk` should verify the installed SDK surfaces before live testing.
- No live OpenAI API call was made during packaging.
