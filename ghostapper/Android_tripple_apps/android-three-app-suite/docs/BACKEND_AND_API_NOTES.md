# Backend and API Notes

Status: **BACKEND_NOT_REQUIRED**, **BACKEND_NOT_CONFIGURED**.

## Current Version (0.1.0)

- All three apps are designed to run **without any backend**.
- If any backend is added in the future, it must be **per-app**; there is no shared backend across all three apps.
- No HTTP clients, Retrofit instances, or WebSockets are configured.

## Future Backend Scenarios

If a backend is introduced later, recommended principles:

- Mobile apps **must not ship** private API keys.
- Use a backend to:
  - Mediate OpenAI or other paid APIs.
  - Provide analytics, remote config, or A/B tests.
- Document each endpoint under `docs/backend/` (to be created if needed).

## Status Labels

- Current: **BACKEND_NOT_REQUIRED**, **BACKEND_NOT_CONFIGURED**.
- Any future endpoints added should be labeled:
  - **BACKEND_REQUIRED**
  - **BACKEND_STUB_ONLY**
  - **BACKEND_ENDPOINT_DOCUMENTED**

## Google Play Compliance Placeholder Wiring — PLACEHOLDER_ONLY

A new compliance placeholder layer has been wired into all three Android apps and into `backend/google-play-compliance-stubs/`.

This is **not production compliance yet**. It is an intentional, loud scaffold for the required Play Console surfaces:
privacy policy URL, terms/EULA URL, app support URL, web account deletion URL, account deletion API, UGC report/block API,
Google Play Billing RTDN webhook, and reviewer account seed data.

Read before Play submission:

- `docs/GOOGLE_PLAY_COMPLIANCE_PLACEHOLDERS.md`
- `backend/google-play-compliance-stubs/README.md`

The placeholders intentionally contain `PLACEHOLDER_ONLY`, `REPLACE_WITH`, and `example.com`. That is correct during
development and must be treated as a release blocker. Run:

```bash
scripts/verify_google_play_placeholders.sh
```

That script exits non-zero while placeholders remain.


## 🚨 Google Play compliance backend contracts are placeholders only

The folder `backend/google-play-compliance-stubs/` reserves backend API contracts and SQL shapes for future compliance modules. It is **not** a running backend.

Reserved future modules:

```text
compliance-account-deletion/
compliance-ugc-reporting/
compliance-user-blocking/
compliance-play-billing-rtdn/
compliance-reviewer-seed-data/
```

Reserved routes:

```text
POST /api/account/delete
POST /api/report-content
POST /api/block-user
POST /webhooks/google-play-billing
```

Do not claim backend compliance until these are implemented in a deployed service with real database migrations, authentication, authorization, visible errors, and test evidence.
