# Launch Blockers / Known Manual Items — V9

This file separates what is already scaffolded from what still must be completed or verified by the contractor before launch.

## Hard launch blockers

1. **Android runtime on emulator/physical device is still not proven in this environment**
   - `assembleDebug` is now proven on a real pod, but install/run UX verification was not completed in this audit.
   - Contractor should install the APK and verify auth/chat/privacy flows on device/emulator.

2. **Google Play Billing is scaffolded, not fully production-proven**
   - Product IDs exist in the app.
   - Play Console products, license test users, purchase verification, acknowledgement/entitlement persistence, and subscription management must be finished/tested.

3. **AdMob / personal ad links need owner values**
   - Ad placeholders and config paths exist.
   - Owner must later drop in real ad IDs and personal promo links.

4. **Legal docs are drafts**
   - Terms/privacy/user agreement drafts exist.
   - Final app store publication may require owner review and Play Console Data Safety answers.

## Important non-blocker notes

- Backend defaults to `ALLOW_SERVER_CHAT_STORAGE=false`, which is privacy-friendly.
- Backend dependencies were installed in this environment and `python -m pytest backend/app/tests -q` passes (`15 passed` after compatibility tests were added).
- RunPod live backend verification was executed on May 2, 2026, including a real authenticated `/api/chat` call that returned an OpenAI response.
- Android Gradle wrapper is included (`android/gradlew`) and `./gradlew clean assembleDebug` was proven on RunPod after Java + Android SDK setup.
- Android stores local chats and local recent-context memory in Room.
- The OpenAI key belongs only on the backend, never inside Android.
- The Android backend URL must be configurable and must end with `/`.
- This release package intentionally excludes runtime DB/cache files.

## Files most likely to need contractor edits

- `android/app/build.gradle.kts`
- `android/app/src/main/java/com/aichatbuddy/app/billing/BillingRepository.kt`
- `android/app/src/main/java/com/aichatbuddy/app/network/ApiModels.kt`
- `android/app/src/main/java/com/aichatbuddy/app/network/BackendApi.kt`
- `backend/app/billing.py`
- `backend/app/main.py`
- `backend/app/openai_client.py`
- `backend/.env.example`
- `runpod_env/backend.env.example`
- `FINAL_CONTRACTOR_HANDOFF_REPORT.md`
