# Compliance Notes – Free Time Calendar Widget

Status: **ACTIVE**, **DRAFT**, **NEEDS_CONTRACTOR_REVIEW**.

## Permissions

- Uses `android.permission.READ_CALENDAR` to read calendar events.
- This is a **dangerous** permission and must be justified in Google Play Data Safety forms.

## Data Handling

- Design intent: read-only access to calendar events to compute busy/free intervals.
- No events are transmitted off-device in MVP.
- No external analytics SDKs are planned for v0.1.0.

## User Messaging

- In-app copy must clearly explain why calendar access is needed.
- Users should be able to revoke calendar access and understand consequences.

All legal text and forms should be reviewed by a qualified professional.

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
