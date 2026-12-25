# FINAL HANDOFF GUIDE — AI Chat Buddy V7

This project is intended to be handed to a contractor as the current master zip.

The contractor should not rebuild it from scratch unless a specific technical reason is documented. The job is to inspect, fix, run, test, deploy, and return a ready-to-launch Android + backend project.

## Current architecture

- Android app frontend.
- FastAPI backend.
- OpenAI API key lives only on the backend.
- Android communicates with the backend.
- Backend is intended to run locally for development and on RunPod for live testing.
- Android stores chat history locally with Room.
- Backend default is not to persist raw chat content unless `ALLOW_SERVER_CHAT_STORAGE=true`.
- Android V7 includes a lightweight local recent-context memory table that sends recent local memory notes to the backend during chat.

## Contractor must provide their own accounts for testing

The contractor must use:

- Their own OpenAI API key.
- Their own RunPod account.

The owner should not provide private production keys for contractor testing.

After successful completion, the owner plans to reimburse $10 to help cover reasonable OpenAI token and RunPod testing usage.

## Required backend environment variables

Create a backend environment file using one of these supported locations:

- `runpod_env/backend.env`
- `runpod_env/.env`
- `backend/.env`
- repo-root `.env`

Minimum required backend variables:

```env
OPENAI_API_KEY=replace_with_contractor_test_key
OPENAI_MODEL=gpt-4.1-mini
JWT_SECRET=replace_with_long_random_secret
DATABASE_URL=sqlite:///./ai_chat_buddy.db
CORS_ORIGINS=*
ALLOW_SERVER_CHAT_STORAGE=false
RUNPOD_PUBLIC_URL=replace_with_runpod_http_service_url_after_deploy
GOOGLE_PLAY_PACKAGE_NAME=com.aichatbuddy.app
```

Optional but expected before public launch:

```env
ADMOB_APP_ID=replace_with_real_admob_app_id
ADMOB_BANNER_AD_UNIT_ID=replace_with_real_banner_ad_unit_id
GOOGLE_PLAY_SERVICE_ACCOUNT_JSON=replace_with_real_service_account_json_or_path_strategy
PERSONAL_AD_CONFIG_PATH=../config/ad_config.json
BILLING_PRODUCTS_CONFIG_PATH=../config/billing_products.json
```

## Local backend run steps

From the project root:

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
curl http://127.0.0.1:8011/api/self-check
```

Expected result: structured JSON responses, with OpenAI marked active only when `OPENAI_API_KEY` is present.

## Backend functional test

Register a test user:

```bash
curl -X POST http://127.0.0.1:8011/api/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"tester@example.com","password":"password12345"}'
```

Copy the returned token.

Send a chat request:

```bash
curl -X POST http://127.0.0.1:8011/api/chat \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer REPLACE_WITH_TOKEN' \
  -d '{"conversation_id":"test-conversation-1","user_message":"Say hello in one sentence.","recent_local_context":[],"client_app_version":"7.0.0","subscription_tier":"unknown","ads_enabled":true,"data_sharing_opt_out":true}'
```

Expected result: assistant response from OpenAI through the backend.

## Android backend URL configuration

The Android app reads the backend URL from Gradle property or environment variable:

```text
AI_CHAT_BUDDY_BACKEND_BASE_URL
```

It must include trailing slash, for example:

```text
https://example-runpod-url.proxy.runpod.net/
```

Ways to set it:

1. Add it to `android/gradle.properties` for local testing.
2. Pass it as an environment variable during build.
3. Use CI/CD secret injection for release builds.

Example:

```properties
AI_CHAT_BUDDY_BACKEND_BASE_URL=https://replace-with-runpod-http-service-url/
AI_CHAT_BUDDY_ADMOB_APP_ID=ca-app-pub-3940256099942544~3347511713
AI_CHAT_BUDDY_ADMOB_BANNER_AD_UNIT_ID=NOT_CONFIGURED
```

## Android build test

From the Android folder:

```bash
cd android
./gradlew clean assembleDebug
```

Gradle wrapper is included in this package (`android/gradlew`). If Android Studio is used, keep Gradle version aligned with `android/gradle/wrapper/gradle-wrapper.properties`.

The contractor should install the debug APK on an emulator or physical Android device and verify:

- App opens.
- Login/register screen appears.
- Register works against the backend.
- Login works against the backend.
- Chat screen opens.
- Message sends to backend.
- AI reply appears.
- New conversation works.
- Clear conversation works.
- Delete all local data works.
- Privacy toggles persist locally.

## Local recent-context memory behavior

V7 includes a basic local memory foundation:

- Messages are stored in local Room storage when `save_chat_history=true`.
- After a successful assistant reply, the app stores a compact local context note in `local_context_memory`.
- On later sends, the app sends a blend of recent local memory notes and recent messages as `recent_local_context`.
- Backend sanitizes this list and includes it in the OpenAI request.
- Clearing/deleting local data removes both messages and memory notes.

The contractor should verify this with a simple continuity test:

1. Ask: `My favorite color for this test is blue. Remember that inside this conversation.`
2. Ask: `What color did I just tell you was my favorite for this test?`
3. Confirm the app passes recent local context to the backend and the assistant can answer correctly.

This is not a full permanent memory product. It is a minimal workable recent-context memory base.

## RunPod deployment expectation

The contractor must deploy the backend to their own RunPod account and verify a live public HTTP service.

Expected flow:

1. Upload or clone the project to RunPod.
2. Add backend environment variables.
3. Install backend dependencies.
4. Start backend on port `8011`.
5. Expose an HTTP service for container port `8011`.
6. Test `/health`, `/api/status`, `/api/self-check` through the public RunPod URL.
7. Build Android pointing to the RunPod URL.
8. Verify Android chat works against the RunPod backend.

Existing helper scripts live in `scripts/`, but the contractor must inspect them before use and must not silently ignore failures.

## Files the contractor must inspect

Backend:

- `backend/app/main.py`
- `backend/app/openai_client.py`
- `backend/app/privacy.py`
- `backend/app/config.py`
- `backend/app/models.py`
- `backend/app/schemas.py`
- `backend/app/tests/test_backend.py`

Android:

- `android/app/src/main/java/com/aichatbuddy/app/ui/screens/Screens.kt`
- `android/app/src/main/java/com/aichatbuddy/app/viewmodel/ChatViewModel.kt`
- `android/app/src/main/java/com/aichatbuddy/app/data/Repositories.kt`
- `android/app/src/main/java/com/aichatbuddy/app/db/Entities.kt`
- `android/app/src/main/java/com/aichatbuddy/app/di/AppContainer.kt`
- `android/app/build.gradle.kts`

Docs/state:

- `README.md`
- `STARTUP_TRUTH_REPORT.md`
- `ops_state/CURRENT_STATE.md`
- `ops_state/NEXT_ACTION.md`
- `docs/UPWORK_HANDOFF_CHECKLIST.md`
- `docs/CONTRACTOR_TEST_EVIDENCE.md`

## Required final contractor report

The contractor must return the fixed project zip plus a report including:

- What was fixed.
- What was tested.
- Whether backend ran locally.
- Whether backend ran on RunPod.
- Whether Android built successfully.
- Whether Android ran on emulator/device.
- Whether Android sent a real chat request to backend.
- Whether OpenAI returned a real response through backend.
- Whether local recent-context memory worked.
- What remains manual before Play Store launch.
- Exact files the owner must edit for final production keys, URLs, ad IDs, book links, and Play Console products.

## Known honest limitation from this preparation environment

Backend tests were attempted here, but this container does not have `sqlalchemy` installed, so pytest could not collect the tests. The contractor must run tests after installing `backend/requirements.txt`.
