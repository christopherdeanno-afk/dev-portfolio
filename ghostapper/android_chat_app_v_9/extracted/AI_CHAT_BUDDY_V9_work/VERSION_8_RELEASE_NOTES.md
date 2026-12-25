# VERSION 8 RELEASE NOTES

V8 is the contractor test-launch handoff pass.

## Added

- `FINAL_CONTRACTOR_HANDOFF_REPORT.md` template the contractor must complete.
- `docs/UPWORK_TEST_LAUNCH_JOB_POST.md`.
- `docs/TEST_LAUNCH_RUNBOOK.md`.
- `scripts/contractor_test_launch_checklist.sh`.
- `scripts/prepare_owner_env_from_examples.sh`.
- `logs/contractor_evidence/` evidence folder.
- Stronger `runpod_env/backend.env.example`.
- Owner drop-in ad config example for Kindle/book promo links.

## Updated

- Backend reported version to 8.0.0.
- Android versionCode/versionName to 8 / 8.0.0.
- Android client app version to 8.0.0.
- README now starts with V8 test-launch instructions.

## Still not claimed

- Android Gradle build was not run in this environment.
- RunPod live deployment was not run in this environment.
- Live OpenAI call was not run in this environment.
- Google Play production launch is not complete.
- Billing/server-side Google Play verification remains NOT_IMPLEMENTED/NOT_CONFIGURED until Play Console and Google API credentials exist.
