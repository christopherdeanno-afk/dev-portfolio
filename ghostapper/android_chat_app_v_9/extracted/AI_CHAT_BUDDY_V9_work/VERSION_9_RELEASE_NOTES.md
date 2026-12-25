# AI Chat Buddy V9 Release Notes

V9 is a contractor-handoff cleanup pass on top of the V8 test-launch package.

## What changed in V9

- Removed generated runtime/cache artifacts from the release package:
  - `.pytest_cache/`
  - Python `__pycache__/` folders
  - local SQLite runtime database file `ai_chat_buddy.db`
  - runtime `logs/` folder, if present
- Bumped project version markers to `9.0.0`.
- Fixed Android `BillingVerifyRequest` model mismatch by adding a default `product_type = "subs"` field so the Android model matches the backend schema more closely.
- Added a contractor-first prehandoff note: `docs/CONTRACTOR_PREHANDOFF_README.md`.
- Added an explicit known-blockers file: `docs/LAUNCH_BLOCKERS_V9.md`.
- Added a release cleanup script: `scripts/clean_release_zip.sh`.
- Updated handoff state files so the next developer knows exactly what changed.

## Honest status

This is still not a guaranteed Play Store launch build. It is a much better handoff package. The next developer still needs to run Android Gradle build, install backend dependencies, deploy/test on RunPod, connect real OpenAI/RunPod/Play Console settings, and return proof.

## Highest-priority contractor checks

1. Run backend after `pip install -r backend/requirements.txt`.
2. Run backend tests.
3. Build Android project in Android Studio.
4. Fix any compile errors from current dependency versions.
5. Deploy backend on RunPod.
6. Configure Android backend URL.
7. Register/login from Android.
8. Send a chat message through backend to OpenAI.
9. Confirm local Room messages and recent local context are working.
10. Fill out `FINAL_CONTRACTOR_HANDOFF_REPORT.md` with real evidence.
