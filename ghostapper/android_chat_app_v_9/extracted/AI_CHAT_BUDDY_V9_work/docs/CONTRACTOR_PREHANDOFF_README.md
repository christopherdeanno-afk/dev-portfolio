# Contractor Prehandoff README — Read This First

You are receiving an existing Android + backend AI Chat Buddy project. Do not rebuild it from scratch unless you document a serious structural reason.

## Your job

Make this project actually run, verify it end-to-end, fix missing/broken pieces, and return a cleaned working zip plus documentation.

## Must use your own accounts for testing

- Use your own OpenAI API key.
- Use your own RunPod account.
- Do not ask the owner for private credentials.
- The owner will replace your test values with their own after handoff.

## First files to read

1. `README.md`
2. `FINAL_HANDOFF_GUIDE.md`
3. `FINAL_CONTRACTOR_HANDOFF_REPORT.md`
4. `docs/LAUNCH_BLOCKERS_V9.md`
5. `docs/TEST_LAUNCH_RUNBOOK.md`
6. `docs/UPWORK_HANDOFF_CHECKLIST.md`
7. `ops_state/CURRENT_STATE.md`
8. `ops_state/NEXT_ACTION.md`
9. `STARTUP_TRUTH_REPORT.md`
10. `FILE_TREE.txt`

## Backend expected workflow

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8011
```

Then test:

```bash
curl http://127.0.0.1:8011/health
curl http://127.0.0.1:8011/api/status
```

Run tests:

```bash
python -m pytest app/tests -q
```

## Android expected workflow

Open `android/` in Android Studio.

Before build, set backend URL in one of these ways:

```properties
AI_CHAT_BUDDY_BACKEND_BASE_URL=https://YOUR-RUNPOD-HTTP-SERVICE-URL/
AI_CHAT_BUDDY_ADMOB_APP_ID=ca-app-pub-XXXXXXXXXXXXXXXX~YYYYYYYYYY
AI_CHAT_BUDDY_ADMOB_BANNER_AD_UNIT_ID=ca-app-pub-XXXXXXXXXXXXXXXX/ZZZZZZZZZZ
```

The backend URL must end with `/` because Retrofit requires it.

## Required real end-to-end proof

The final handoff must prove:

- Backend installs dependencies.
- Backend starts.
- `/health` works.
- `/api/status` works.
- OpenAI call works through backend.
- Android project opens.
- Android app builds.
- Android app installs/runs.
- Android can register/login.
- Android can send a message.
- Android receives assistant response from backend.
- Local Room storage saves messages.
- Local recent-context memory is created and included in later chat requests.
- Privacy controls at least minimally work.
- Any remaining blockers are named with file paths.

## Do not hide failures

If something does not work, say exactly what failed, where, and how to reproduce it. Do not call this ready unless it was actually run.
