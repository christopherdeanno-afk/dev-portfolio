# Testing Guide

Validation checklist for the current Fitness Coach build.

## 1) Preflight

```bash
cd ~/Desktop/Fitness_Coach
source .venv/bin/activate
python3 check_setup.py
```

## 2) Rebuild Index

```bash
./run.sh --index
```

Expected:
- indexing completes without exception
- `data/db/rag_index.sqlite` exists

## 3) Web Smoke Test

```bash
./run.sh
```

Open `http://127.0.0.1:8000` and verify:
- welcome message visible
- sending a message returns an assistant reply
- sidebar shows model + rag chunk count

## 4) API Smoke Tests

Status:
```bash
curl http://127.0.0.1:8000/api/status
```

Chat:
```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Calculate my protein target for 90kg and moderate activity"}'
```

History:
```bash
curl "http://127.0.0.1:8000/api/chat/history?limit=5"
```

## 5) Behavior Tests

### A. Tool call test

Prompt:
- `Calculate my macros (90kg, 180cm, 35yo, male, moderate activity)`

Expected:
- response succeeds
- `tools_used` includes macro function

### B. Capability self-awareness test

Prompt:
- `How does your memory work in this app?`

Expected:
- response references app code/docs with citations
- no fabricated UI controls

### C. Evidence fallback test

Prompt:
- ask a niche question with likely no coverage

Expected:
- either cited answer or explicit `Evidence status: UNVERIFIED`

### D. Citation gate strictness test

Prompt:
- factual “why/how” question tied to corpus

Expected:
- non-tool factual answer includes source-style citations
- no silent hallucinated certainty

## 6) Memory Persistence Test

1. Send: `My weight is 112kg and my goal is fat loss.`
2. Send: `What did I just tell you about my weight and goal?`
3. Restart server.
4. Ask again: `What weight did I give you earlier?`

Expected:
- app recalls details (subject to retrieval relevance)
- DB file grows: `data/db/chat_memory.sqlite`

## 7) Regression Checks After Changes

Run after any retrieval/memory/doc updates:

- `./run.sh --index`
- web smoke test
- API smoke tests
- one tool call test
- one citation-heavy research test
- one memory recall test
