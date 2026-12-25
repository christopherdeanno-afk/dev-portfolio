# 🚨 GOOGLE PLAY COMPLIANCE PLACEHOLDER MAP — DO NOT SHIP UNTIL GREEN

Status: **PLACEHOLDER_ONLY / INTENTIONALLY NOT PRODUCTION-COMPLIANT**  
Audience: **future AI agents, human developers, contractors, reviewers, and the project owner**  
Rule: **These placeholders are wired so integration is easy. They are NOT proof of compliance.**

## Non-negotiable warning

This repository contains **reserved app UI, constants, backend contracts, database schema, and verification hooks** for Google Play compliance work.

That means:

- The app has places where compliance actions belong.
- The backend has named routes and schema shapes to implement.
- The docs describe the required production modules.
- The verifier can detect remaining placeholder tokens.

It does **not** mean:

- There is a real hosted privacy policy.
- There is a real hosted terms/EULA page.
- There is a real hosted support page.
- There is a real web-based account deletion page.
- There is a real backend service.
- There is a real production database.
- There is a real Google reviewer account.
- There is a real UGC moderation system.
- There is a real Google Play Billing RTDN integration.

**Shipping with these placeholders still present can cause Google Play rejection.**

## The intended integration model

The project owner intends to build each compliance item as a separate real project/module, then drop it into the reserved slot.

Recommended module/folder names:

```text
compliance-account-deletion/
compliance-privacy-policy/
compliance-terms-eula/
compliance-support-page/
compliance-ugc-reporting/
compliance-user-blocking/
compliance-play-billing-rtdn/
compliance-reviewer-seed-data/
```

Integration flow:

```text
placeholder exists
→ build real compliance module
→ drop module/folder into repo or backend
→ wire app config/API calls to the real module
→ remove PLACEHOLDER_ONLY / REPLACE_WITH / example.com
→ run verifier
→ run Android build/lint/test reports
→ only then prepare Play Console submission
```

## Compliance placeholder inventory

| Compliance piece | Placeholder currently present | Real module to build | Production completion criteria |
| --- | --- | --- | --- |
| Privacy Policy | App Settings links + constants | `compliance-privacy-policy/` | Public HTTPS URL, HTTP 200, app links to it, policy matches collected data |
| Terms / EULA | App Settings links + constants | `compliance-terms-eula/` | Public HTTPS URL, HTTP 200, app links to it, includes UGC rules if UGC exists |
| App Support | App Settings links + constants | `compliance-support-page/` | Public HTTPS URL, HTTP 200, contains working support contact/process |
| Web Account Deletion | App Settings links + backend route reservation | `compliance-account-deletion/` | Public HTTPS deletion page, in-app deletion action, backend deletion workflow, audit trail |
| UGC Report Content | Backend route reservation + docs | `compliance-ugc-reporting/` | Report button on every UGC item, persisted moderation queue, visible confirmation/errors |
| Block User | Backend route reservation + docs | `compliance-user-blocking/` | Block button on every user/UGC surface, enforced across all feeds/search/profile/message queries |
| Google Play Billing RTDN | Webhook route + entitlement schema reservation | `compliance-play-billing-rtdn/` | Pub/Sub webhook, Developer API verification, server-side entitlement sync |
| Reviewer Account | SQL seed placeholder + docs | `compliance-reviewer-seed-data/` | Permanent reviewer credentials, seeded realistic data, no 2FA/device lock, documented reset path |

## App-side placeholder locations

Each app has a compliance placeholder object. These are the app-side seams future code should replace or extend:

```text
apps/local-first-habit-tracker/src/main/java/com/example/localfirsthabittracker/compliance/PlayCompliancePlaceholders.kt
apps/free-time-calendar-widget/src/main/java/com/example/freetimewidget/compliance/PlayCompliancePlaceholders.kt
apps/silent-communicator-text-board/src/main/java/com/example/silentcommunicatortextboard/compliance/PlayCompliancePlaceholders.kt
```

Each app's UI must keep compliance links reachable from a user-visible settings/help/about area.

Before release, every placeholder constant must become a real production value.

## Backend/API placeholder locations

The backend placeholder contract is here:

```text
backend/google-play-compliance-stubs/README.md
backend/google-play-compliance-stubs/openapi.placeholder.yaml
backend/google-play-compliance-stubs/schema.placeholder.sql
```

Reserved routes:

```text
POST /api/account/delete
POST /api/report-content
POST /api/block-user
POST /webhooks/google-play-billing
```

These routes are **contracts**, not a running backend. A real backend module must implement them.

## Database placeholder locations

The placeholder SQL schema reserves tables for:

```text
app_users
account_deletion_requests
ugc_reports
user_blocks
play_billing_entitlements
reviewer_seed_accounts
```

These tables are not production until a real database migration system, environment config, auth model, and deployment target exist.

## What each future AI/dev must do before claiming compliance

A future AI/dev must not say "compliance is done" unless all of this is true:

1. The related placeholder module has been replaced by a real implementation.
2. The app calls the real implementation, not placeholder constants.
3. The backend route exists in a running service.
4. The database migration exists and has been applied.
5. User-visible flows have success and failure states.
6. Failures are loud; no silent success, swallowed exception, or fake confirmation.
7. Production URLs return HTTP 200.
8. `scripts/verify_google_play_placeholders.sh` passes.
9. Android build/test/lint reports were rerun after the replacement.
10. The docs were updated with the real URLs, backend deployment target, and data retention behavior.

## Release-blocking verifier

Run this before any release attempt:

```bash
scripts/verify_google_play_placeholders.sh
```

Expected current behavior: **FAIL**.

That failure is intentional until real production compliance modules replace these placeholders.

Also run:

```bash
grep -R "PLACEHOLDER_ONLY\|REPLACE_WITH\|example.com" .
```

Any release build containing those strings is considered **blocked**.

## App feature status right now

Current apps are local-first and do **not** currently ship production account creation, public UGC, or IAP/subscriptions.

| App | Accounts | Public UGC | IAP/subscriptions | Compliance placeholders wired |
| --- | --- | --- | --- | --- |
| Local-First Habit Tracker | Disabled | Disabled | Disabled | Yes |
| Free Time Calendar Widget | Disabled | Disabled | Disabled | Yes |
| Silent Communicator Text Board | Disabled | Disabled | Disabled | Yes |

If any of those features are enabled later, the corresponding compliance placeholder becomes a **hard launch blocker**.

## Do not fake these

Never implement a fake "delete account" button that only shows a toast.  
Never implement a fake "report" button that does not persist a report.  
Never implement a fake "block" button that does not enforce blocking in queries.  
Never implement a fake billing webhook that trusts client-side purchases.  
Never give Google a reviewer account with an empty app state.  
Never hide placeholder status in docs.

Loud unfinished work is acceptable. Quiet fake compliance is not.
