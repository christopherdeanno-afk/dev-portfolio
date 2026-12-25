# VERSION 9 SMOKE TEST RESULTS

## Commands run during packaging

```text
python -m compileall app
python -m pytest -q
run_self_check('version-9-final')
generate_truth_report('version-9-final')
```

## Results

```text
compileall: passed
pytest: 31 passed
truth report: SUCCESS
self-check: FAILED_SELF_TEST in packaging container only because the local container exposes an `/openai` namespace stub but does not have the real OpenAI Python SDK distribution installed
live OpenAI API test: not attempted
```

## What this means

The project code parses and the test suite passes. The SDK layer is present, but this packaging container cannot prove the real SDK because the real `openai` package is not installed here. That is not hidden: the app writes it into `OPENAI_SDK_STATE.md` and `SELF_CHECK_REPORT.md`.

After installing `requirements.txt` in the real app environment, open `/app/openai-sdk` and run the offline SDK inspection. Then add `OPENAI_API_KEY` and run the approval-required live smoke test.
