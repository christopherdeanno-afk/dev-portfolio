# Test Launch Runbook

Goal: prove the real core loop:

```text
Android -> RunPod backend -> OpenAI -> Android
```

and prove Android local Room history survives app restart.

## 1. Backend local test

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd ..
python -m pytest -q backend/app/tests
```

## 2. Create pod env

```bash
cp runpod_env/backend.env.example runpod_env/backend.env
nano runpod_env/backend.env
```

Set at least:

```bash
OPENAI_API_KEY=...
JWT_SECRET=...
HOST=0.0.0.0
PORT=8000
ALLOW_SERVER_CHAT_STORAGE=false
```

## 3. Start backend

```bash
scripts/runpod_start_backend.sh
```

or manually:

```bash
set -a
source runpod_env/backend.env
set +a
uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

## 4. Verify backend

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/status
curl http://127.0.0.1:8000/api/self-check
```

## 5. Verify auth/chat through backend

Register:

```bash
curl -s -X POST http://127.0.0.1:8000/api/auth/register   -H 'Content-Type: application/json'   -d '{"email":"test@example.com","password":"TestPass123!"}'
```

Use token in `/api/chat`:

```bash
TOKEN='paste-token'
curl -s -X POST http://127.0.0.1:8000/api/chat   -H "Authorization: Bearer $TOKEN"   -H 'Content-Type: application/json'   -d '{"conversation_id":"manual-test-1","user_message":"Say hello in one sentence.","recent_local_context":[],"client_app_version":"9.0.0","subscription_tier":"unknown","ads_enabled":true,"data_sharing_opt_out":true}'
```

## 6. Android test

Build with real backend URL:

```bash
cd android
./gradlew assembleDebug -PAI_CHAT_BUDDY_BACKEND_BASE_URL=https://YOUR-POD-URL/
```

If `./gradlew` is missing in a returned project revision, use installed Gradle as fallback:

```bash
gradle assembleDebug -PAI_CHAT_BUDDY_BACKEND_BASE_URL=https://YOUR-POD-URL/
```

Run on emulator/device. Verify:

1. Register/login.
2. Send first message.
3. Receive OpenAI reply.
4. Send second message.
5. Confirm backend logs show recent local context count/content was received, with content redacted in any saved logs.
6. Kill app.
7. Reopen app.
8. Confirm conversation/messages still appear.
9. Clear chat.
10. Kill/reopen again and confirm messages are gone.

## 7. Evidence

Put evidence in:

```text
logs/contractor_evidence/
```

Then complete:

```text
FINAL_CONTRACTOR_HANDOFF_REPORT.md
```
