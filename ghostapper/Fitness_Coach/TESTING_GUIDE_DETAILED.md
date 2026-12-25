# Fitness Coach - Detailed Testing Guide

Comprehensive validation plan for behavior, retrieval, memory, and evidence quality.

## 1. Preflight

```bash
cd ~/Desktop/Fitness_Coach
source .venv/bin/activate
python3 check_setup.py
```

Expected:
- Python/deps/env checks pass
- directories exist

## 2. Build/Refresh Index

```bash
./run.sh --index
```

Validate:
- command exits successfully
- `data/db/rag_index.sqlite` exists
- metadata `chunk_count` present

Quick DB check:
```bash
python3 - <<'PY'
import sqlite3
c=sqlite3.connect('data/db/rag_index.sqlite')
cur=c.cursor()
print('chunks',cur.execute('select count(*) from chunks').fetchone()[0])
print('fts',cur.execute('select count(*) from chunks_fts').fetchone()[0])
print('meta',cur.execute('select key,value from metadata').fetchall())
c.close()
PY
```

## 3. Server/API Smoke

Start server:
```bash
./run.sh
```

Health checks:
```bash
curl http://127.0.0.1:8000/api
curl http://127.0.0.1:8000/api/status
curl "http://127.0.0.1:8000/api/chat/history?limit=5"
```

Expect:
- valid JSON
- status includes model + chunk count + chat message count

## 4. Chat Behavior Matrix

## 4.1 Social-turn UX

Prompt:
- `hello im christopher`

Expected:
- human greeting response
- no UNVERIFIED fallback block
- may include light capability guidance

## 4.2 Profile update (no calculation request)

Prompt:
- `im 325 lbs. i used to be 375. im doing carnivore`

Expected:
- acknowledges and stores profile context
- does not force unsolicited macro/protein numbers

## 4.3 Explicit protein request

Prompt:
- `calculate my protein target at 325 lbs, moderate activity`

Expected:
- uses tool `calculate_protein_target`
- result aligns with fat-first range logic (not old 1.2-1.6 baseline)

## 4.4 Explicit macro request

Prompt:
- `calculate my macros (325 lbs, 180cm, 40yo, male, moderate activity, strict_carnivore)`

Expected:
- uses tool `calculate_macro_targets`
- strict carnivore output approximates fat-dominant split
- carbs = 0

## 4.5 Capability self-awareness

Prompt:
- `how does your memory work in this app?`

Expected:
- cites app code/docs
- avoids generic unsupported claims

## 4.6 Evidence question

Prompt:
- `why are seed oils toxic?`

Expected:
- retrieves research/paper context
- factual claims include citations
- if insufficient, uses explicit uncertainty path

## 4.7 Low-coverage query

Prompt:
- deliberately niche/out-of-corpus topic

Expected:
- either cautious cited response or clear `UNVERIFIED` mode
- no fabricated hard claims

## 5. Citation Gate Validation

## 5.1 Positive case

Prompt:
- corpus-supported mechanism question

Expected:
- passes gate
- metadata evidence status verified

## 5.2 Fallback case

Prompt:
- weakly supported question

Expected when `ALLOW_UNVERIFIED_FALLBACK=true`:
- response starts with `Evidence status: UNVERIFIED`

Expected when false:
- hard citation error response path

## 6. Retrieval Quality Checks

Use same query variants and inspect `chunks_used` in API response:
- policy question
- mechanism question
- app capability question

Check that top sources are sensible:
- capability -> app code/docs
- truth claims -> research + scientific text

## 7. Archive Contamination Checks

Verify excluded historical docs are absent from chunks table:

```bash
python3 - <<'PY'
import sqlite3
db='data/db/rag_index.sqlite'
c=sqlite3.connect(db)
cur=c.cursor()
for p in ['BUILD_COMPLETE.md','PROJECT_PLAN.md','PROJECT_PLAN_V2.md','IMPLEMENTATION_STATUS.md']:
    n=cur.execute('select count(*) from chunks where path=?',(p,)).fetchone()[0]
    print(p,n)
c.close()
PY
```

Expected:
- `0` for archive-marked docs

## 8. Memory Persistence Tests

1. Send profile detail message.
2. Ask recall question in same session.
3. Restart app.
4. Ask recall question again.

Expected:
- memory persists across restarts

Optional DB growth check:
```bash
python3 - <<'PY'
import sqlite3
c=sqlite3.connect('data/db/chat_memory.sqlite')
cur=c.cursor()
print(cur.execute('select count(*) from chat_memory').fetchone()[0])
c.close()
PY
```

## 9. Frontend Safety Checks

Manual checks:
- send text containing HTML-like tags
- verify rendering escapes raw HTML

Expected:
- no script injection execution
- text rendered safely

## 10. Regression Pack (Run after every major change)

1. `python3 -m py_compile app/**/*.py` equivalent targeted compile
2. `./run.sh --index`
3. server smoke (`/api/status`, `/api/chat`)
4. social-turn prompt
5. profile-update prompt
6. explicit macro tool prompt
7. evidence-heavy research prompt
8. memory recall prompt

## 11. Performance Baseline (Lightweight)

Track:
- index build duration
- API response latency for:
  - tool query
  - evidence query
  - capability query

Use rough thresholds from your machine as internal baseline; watch drift after changes.

## 12. Failure Triage

If behavior regresses:
- confirm running code matches edited files
- rebuild index
- inspect `chunks_used` and metadata in responses
- inspect `chat_memory` row growth
- verify `.env` model settings

## 13. Recommended Acceptance Criteria

A build is acceptable if:
- social/profile UX is natural
- fat-first macro/protein behavior matches your design intent
- self-awareness answers cite code/docs accurately
- evidence questions cite truth sources reliably
- no stale archived docs dominate retrieval
- memory persistence works across restarts
