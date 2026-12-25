# VERSION 6 RELEASE NOTES — AI Chat Buddy

## V6 focus

Pushed the project closer to handoff-ready so an Upwork contractor only needs to supply temporary credentials/config, run it on a pod, build Android, and document evidence.

## Completed in V6

- Added `runpod_env/` runtime environment drop zone.
- Added `local_secrets/` README and gitignore protection.
- Backend now loads env from:
  - `runpod_env/.env`
  - `runpod_env/backend.env`
  - `backend/.env`
  - root `.env`
- Added SSH-friendly `scripts/pod_control.sh`.
- Added shared `scripts/_load_runpod_env.sh`.
- Updated RunPod scripts to load env from `runpod_env/backend.env`.
- Android Gradle now accepts backend URL and AdMob IDs from Gradle properties or environment variables.
- Added real AdMob banner container path using `AdView`, while still showing `NOT_CONFIGURED` if IDs are missing.
- Added personal ad repository that calls backend `/api/ads/personal-banner`.
- Wired personal ad state into chat UI.
- Expanded BillingRepository to connect to Play Billing, query ProductDetails, and launch purchase flow when Play Console products are configured.
- Wired subscription buttons and Tip Jar buttons to BillingRepository.
- Added privacy toggles for local history, data sharing opt-out, and ad personalization opt-out.
- Added owner management guide.
- Added Upwork handoff checklist.
- Added contractor test evidence template.
- Updated backend self-check for runtime env, AdMob config, and pod control menu.
- Updated version numbers to `6.0.0`.

## Still not configured

- OpenAI key.
- RunPod public URL.
- AdMob app ID and banner ad unit ID.
- Personal ad config links.
- Google Play Console product setup.
- Google Play server-side verification credentials.
- Final Privacy Policy / Terms hosted URLs.

## Still not fully implemented

- Server-side Google Play Developer API purchase verification.
- In-app legal document renderer with versioned acceptance history.
- Android build verification in this environment.
- Play Console release submission.

## Tested here

- Python compile.
- Backend tests.
- Required file existence checks.

## Not tested here

- Android Gradle build.
- Live OpenAI request.
- Live RunPod deployment.
- Live Google Play Billing purchase.
- Live AdMob ad loading.
