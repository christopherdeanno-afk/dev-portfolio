# Compliance Module Integration Plan

Status: **ACTIVE / RELEASE-BLOCKING UNTIL REAL MODULES EXIST**

This file exists so future AI agents and contractors understand the project owner's intended workflow:

> Build each Google Play compliance requirement as its own real module/project, then integrate it into the existing placeholder slots.

## Required future modules

Create or import these folders when the real implementations are ready:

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

## How to integrate a module

For each module:

1. Read `docs/GOOGLE_PLAY_COMPLIANCE_PLACEHOLDERS.md`.
2. Find the app-side placeholder constants in each app's `PlayCompliancePlaceholders.kt`.
3. Replace placeholder URLs/routes with real config values.
4. Wire UI actions to real API calls where applicable.
5. Implement the backend route/database migration where applicable.
6. Add visible loading/success/error states.
7. Remove placeholder markers only when the flow works.
8. Run:

```bash
scripts/verify_google_play_placeholders.sh
scripts/setup_android_sdk_local_properties.sh
scripts/collect_popos_reports.sh
```

9. Update this document with the implemented module location, production URL, database table/migration, and test result.

## Module acceptance checklist

A module is accepted only when this checklist is complete.

```text
[ ] Real implementation exists.
[ ] App-side entry point is wired.
[ ] Backend route exists, if needed.
[ ] Database table/migration exists, if needed.
[ ] Errors are visible and fail fast.
[ ] No fake success state exists.
[ ] Placeholder tokens removed.
[ ] Verifier passes.
[ ] Build/test/lint reports rerun.
[ ] Documentation updated.
```

## Current module status

| Module | Current status | Launch blocker when |
| --- | --- | --- |
| `compliance-account-deletion/` | Not implemented; placeholder contract only | Any app supports accounts |
| `compliance-privacy-policy/` | Not implemented; placeholder URL only | Always before Play submission |
| `compliance-terms-eula/` | Not implemented; placeholder URL only | Always before Play submission; especially UGC |
| `compliance-support-page/` | Not implemented; placeholder URL only | Always before Play submission |
| `compliance-ugc-reporting/` | Not implemented; placeholder contract only | Any user content is visible to other users |
| `compliance-user-blocking/` | Not implemented; placeholder contract only | Any user content/profile is visible to other users |
| `compliance-play-billing-rtdn/` | Not implemented; placeholder contract only | Any IAP/subscription exists |
| `compliance-reviewer-seed-data/` | Not implemented; placeholder SQL only | Any app has login/gated state or non-obvious data |

## Important wording rule

Do not write "done" or "compliant" in future reports unless the verifier passes and production URLs/backends exist.

Use these labels instead:

```text
PLACEHOLDER_ONLY
WIRED_BUT_NOT_IMPLEMENTED
IMPLEMENTED_NOT_DEPLOYED
DEPLOYED_NEEDS_VERIFICATION
PRODUCTION_READY_VERIFIED
```
