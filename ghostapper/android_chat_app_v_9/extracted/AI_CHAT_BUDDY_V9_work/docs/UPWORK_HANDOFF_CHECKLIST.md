# Upwork handoff checklist — AI Chat Buddy V6

Goal: contractor must prove the app runs end-to-end with their own temporary OpenAI key and their own RunPod account before handing it back.

Budget expectation: this repo is prepared so the contractor should mainly configure, build, test, document evidence, and package.

## Contractor must do

1. Create a RunPod pod or equivalent Linux GPU/CPU pod.
2. Clone/unzip this repo on the pod.
3. Copy `runpod_env/backend.env.example` to `runpod_env/backend.env`.
4. Fill their own temporary:
   - `OPENAI_API_KEY`
   - `JWT_SECRET`
   - `RUNPOD_PUBLIC_URL`
   - `AI_CHAT_BUDDY_BACKEND_BASE_URL`
5. Start backend with `scripts/pod_control.sh` or `scripts/runpod_start_backend.sh`.
6. Prove:
   - `GET /health` returns SUCCESS.
   - `GET /api/self-check` writes evidence to `ops_state/SELF_CHECK_REPORT.md`.
   - Register/login works.
   - Authenticated `/api/chat` returns a real AI response using their OpenAI key.
   - Raw chat content is not permanently stored by backend by default.
7. Configure Android backend URL for the pod.
8. Build Android on pod or Android Studio.
9. Install on an emulator/device.
10. Prove:
    - Login/register works.
    - Chat works against live backend.
    - Local chat survives app restart.
    - Clear current chat works.
    - Delete all local history works.
    - Tip Jar buttons do not fake purchases when Play Console is not configured.
    - Ads show NOT_CONFIGURED when AdMob is not configured.
11. Fill `docs/CONTRACTOR_TEST_EVIDENCE.md`.
12. Return zip plus clear instructions for replacing their temporary keys with owner keys.

## Contractor must not do

- Do not hardcode OpenAI key in Android.
- Do not commit secrets.
- Do not fake billing success.
- Do not fake ads loaded.
- Do not claim Play Console compliance is complete.
- Do not enable raw chat logging unless explicitly instructed.

## Acceptance evidence required

- Backend terminal log.
- Self-check JSON from `logs/self_checks/`.
- Screenshot or copied curl output from `/health`.
- Screenshot or copied curl output from successful real `/api/chat`.
- Android build output or exact Gradle failure.
- APK/AAB path if build succeeds.
- Updated `STARTUP_TRUTH_REPORT.md` with tested/not-tested truth.
