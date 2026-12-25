# AI Chat Buddy — V9 Test Launch Handoff Package

This package is meant to be sent to a contractor for a **real test launch**, not a from-scratch rebuild.

Core proof required:

```text
Android -> RunPod/pod backend -> OpenAI -> Android
```

and:

```text
Android local Room messages survive app restart and recent local context is sent with later chat requests.
```

Key contractor files:

- `docs/UPWORK_TEST_LAUNCH_JOB_POST.md`
- `docs/TEST_LAUNCH_RUNBOOK.md`
- `FINAL_CONTRACTOR_HANDOFF_REPORT.md`
- `scripts/contractor_test_launch_checklist.sh`
- `runpod_env/backend.env.example`


# AI Chat Buddy Core Scaffold (originated in V2)

AI Chat Buddy is an Android chat app scaffold with a RunPod-hosted FastAPI backend. The phone is only the client. The backend owns the OpenAI API key, billing verification, ad configuration, logs, cost tracking, and operational state.

This is V2 of the scaffold. It is designed to be honest: missing production services are marked `NOT_CONFIGURED` or `NOT_IMPLEMENTED` instead of fake-success placeholders.

## Repository layout

- `android/` — Android Kotlin/Compose app scaffold.
- `backend/` — FastAPI backend with auth, chat, conversations, billing/ad entry points, self-check, and logs.
- `config/` — Example ad and billing configuration.
- `docs/` — Deployment, compliance, billing, ads, privacy, and Google Play notes.
- `ops_state/` — Human-readable state files so the project can be resumed without guessing.
- `scripts/` — RunPod bootstrap/start/build/self-check helpers.

## Backend quick start

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8011
```

Then open:

```text
http://127.0.0.1:8011/health
http://127.0.0.1:8011/api/self-check
```

## Required production environment variables

```text
OPENAI_API_KEY=your_real_key
OPENAI_MODEL=gpt-4.1-mini
JWT_SECRET=long_random_secret
DATABASE_URL=sqlite:///./ai_chat_buddy.db
CORS_ORIGINS=*
```

## Core backend endpoints

```text
GET  /health
GET  /api/status
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
POST /api/auth/logout
POST /api/auth/delete-account
GET  /api/conversations
POST /api/conversations
PATCH /api/conversations/{conversation_id}
DELETE /api/conversations/{conversation_id}
GET  /api/conversations/{conversation_id}/messages
POST /api/conversations/{conversation_id}/clear
POST /api/chat
GET  /api/export
POST /api/privacy/data-sharing-opt-out/{enabled}
GET  /api/ads/personal-banner
POST /api/billing/verify
GET  /api/billing/status
GET  /api/self-check
GET  /api/capabilities
GET  /api/costs
```

## Android truth

The Android side is an app scaffold with modules declared for Compose UI, Room persistence, Retrofit networking, encrypted token storage, Play Billing, and AdMob. It is not yet a polished final Play Store binary. The next real work is wiring the UI screens to repositories/viewmodels and replacing test IDs/config examples with your production RunPod URL, Play Billing IDs, AdMob IDs, privacy policy URL, and signing setup.

## V2 truth

Read `STARTUP_TRUTH_REPORT.md` and `VERSION_2_RELEASE_NOTES.md` before continuing work.


## V5 continuation notes

V5 adds backend structured exception handlers, FastAPI lifespan startup, privacy sanitizer/redaction helpers, Android local data export scaffold, and Android privacy settings repository. Backend tests pass here. Android Gradle build was not run here.

## V7 handoff note

This zip includes the V7 handoff-hardening pass. The Android app now has a minimal local recent-context memory foundation using Room. It stores compact local memory notes per conversation, includes them in `recent_local_context` when sending to the backend, and deletes them with local data deletion controls. The backend remains the only place the OpenAI API key belongs.

Read `FINAL_HANDOFF_GUIDE.md` and `VERSION_7_RELEASE_NOTES.md` before assigning or accepting contractor work.


## V9 contractor note

Before starting work, read `docs/CONTRACTOR_PREHANDOFF_README.md` and `docs/LAUNCH_BLOCKERS_V9.md`. V9 removed runtime/cache artifacts and fixed an Android billing request model mismatch. This package still requires real Android build testing, backend dependency installation, RunPod deployment testing, and OpenAI live-call verification.
