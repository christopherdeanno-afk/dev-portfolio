# Compliance Notes – Silent Communicator Text Board

Status: **ACTIVE**, **DRAFT**, **NEEDS_CONTRACTOR_REVIEW**.

## Permissions

- No dangerous permissions expected; app primarily controls orientation and brightness at window level.
- No user account, no contacts, no location, no microphone/camera.

## Data Handling

- MVP design: no network access, no remote services.
- If phrase history is added, it is stored locally on device.

## Data Safety

- Data Safety form should reflect local-only data if no backend or analytics are added.
- If analytics or backend are introduced, update this doc and the Data Safety form.

All legal and store listing text should be reviewed by a qualified professional.

## Google Play Compliance Placeholder Wiring — PLACEHOLDER_ONLY

This app now has a Settings-screen compliance panel backed by:

`src/main/java/.../compliance/PlayCompliancePlaceholders.kt`

The panel exposes placeholder links for Privacy Policy, Terms/EULA, App Support, and Web Account Deletion.
It also lists reserved backend routes for account deletion, UGC report/block, and Google Play Billing RTDN.

Current status for this app:
- Account creation: disabled
- Public UGC: disabled
- IAP/subscriptions: disabled
- Play compliance placeholders: wired, visible, and intentionally not production-ready

Before Play submission, replace all `example.com`, `PLACEHOLDER_ONLY`, and `REPLACE_WITH` values and implement any backend
routes that match features actually enabled in this app.
