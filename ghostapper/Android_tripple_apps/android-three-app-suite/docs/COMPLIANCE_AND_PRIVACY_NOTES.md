# Compliance and Privacy Notes (Suite-Level)

Status: **ACTIVE**, content **DRAFT**, **NEEDS_CONTRACTOR_REVIEW**.

## Permissions Overview

- **Silent Communicator Text Board**
  - Primarily uses display and orientation features.
  - No dangerous permissions expected.

- **Local-First Habit Tracker**
  - Local data stored on device (Room DB).
  - No account, no cloud sync in MVP.

- **Free Time Calendar Widget**
  - Requires READ_CALENDAR (dangerous permission).
  - Highest Data Safety scrutiny.

## Data Safety (Google Play Console)

- Suite design goal: **minimal data collection**.
- No advertising or analytics SDKs with invasive tracking in v0.1.0.
- Ads/Billing integrations are **STUB_ONLY** at this stage.

## Legal Copy and URLs

- Real privacy policy, terms, and support pages are **NOT_INCLUDED**.
- Config placeholders under `config/` should specify:
  - `SUITE_PRIVACY_POLICY_URL`
  - `SUITE_TERMS_URL`
  - `SUITE_SUPPORT_EMAIL`
- All legal text is **DRAFT** and **NEEDS_CONTRACTOR_REVIEW**.

## Account / Data Deletion

- No accounts planned for MVPs.
- Data is local-only; uninstalling app removes local data.
- If future backends introduce accounts, update this doc and per-app docs.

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
