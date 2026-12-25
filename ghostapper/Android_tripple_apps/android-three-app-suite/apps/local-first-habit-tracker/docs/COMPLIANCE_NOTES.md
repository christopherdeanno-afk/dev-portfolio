# Compliance Notes – Local-First Habit Tracker

Status: **ACTIVE**, **DRAFT**, **NEEDS_CONTRACTOR_REVIEW**.

## Data Handling

- Data is stored locally in a Room database.
- No accounts, no cloud sync, no remote servers in MVP.

## Data Safety Expectation

- Google Play Data Safety form should reflect **local-only** data storage.
- If analytics or a backend is ever introduced, update this doc and Data Safety.

## User Controls

- Users should be able to:
  - See what data is stored (habits and completion history).
  - Export and delete local data.

All legal text must be vetted by a qualified professional.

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
