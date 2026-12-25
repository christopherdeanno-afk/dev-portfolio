# VERSION_RELEASE_NOTES – Android Three-App Suite

## Version 0.1.0 – Initial Multi-App Scaffold

Status: **ACTIVE**, baseline scaffold for all three apps.

### Summary

- Created a **multi-module Android project** containing:
  - `apps/free-time-calendar-widget`
  - `apps/local-first-habit-tracker`
  - `apps/silent-communicator-text-board`
- Added docs-heavy, source-zip-friendly structure and config examples.
- Implemented basic Android app skeletons with Compose-based UIs.

### Implemented in This Version (WORKING / ACTIVE)

- Root project configuration and Gradle setup (not yet build-verified).
- Per-app `MainActivity`, manifest, and simple UI entry points.
- Root and per-app documentation skeletons:
  - `README.md`, `ROADMAP.md`, `TODO.md`
  - `STARTUP_TRUTH_REPORT.md`
  - Handoff and contractor guides.
- `config/` and per-app config examples with **NEEDS_ENV** placeholders.

### Stub-Only or Not Configured in This Version

- Ads and Billing: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, no real IDs.
- Calendar integration for Free Time Widget: **STUB_ONLY**.
- Advanced habit analytics and reminders: **NOT_IMPLEMENTED**.
- Silent board premium features and history persistence: **STUB_ONLY**.

### Not Yet Verified

- Gradle sync and actual builds (no Android Studio/Gradle execution in this environment).
- Runtime behavior on physical devices/emulators.
- Google Play Store readiness, including Data Safety declarations.

### Upgrade Notes for Next Version

When preparing **0.2.0+**, update this file with:

- Which apps are now fully **WORKING** for their MVP scope.
- Which tests were added and what they cover.
- Any breaking API or config changes.
- Any new modules under `shared/` or new backend integrations.
