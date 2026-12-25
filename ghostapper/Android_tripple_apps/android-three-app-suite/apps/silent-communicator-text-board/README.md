# Silent Communicator Text Board

Status: **ACTIVE**, core MVP **WORKING**. Auto text-sizing algorithm is **ACTIVE**, **NOT_VERIFIED**; phrase history is **WORKING**, **NOT_VERIFIED**.

This app displays a user’s message as a **full-screen, high-brightness text board** for silent communication in loud or quiet environments (e.g., bars, clubs, airports).

## Package and IDs (PLACEHOLDER)

- Application ID / namespace: `com.example.silentcommunicatortextboard` (**STUB_ONLY**, change before release).

## Build & Run

Preferred: open this folder as a **standalone Gradle project root** in Android Studio.

Steps:

1. In Android Studio, choose `File → Open...` and select this folder (`apps/silent-communicator-text-board`, the one containing `settings.gradle.kts`).
2. Let Gradle sync, then select the `app` run configuration.
3. Run on a device or emulator.

For CLI-only environments, you can run from this folder:

```bash
scripts/build_debug.sh
scripts/run_tests.sh
```

Current UI and behavior:

- Input screen with text field and Display button.
- Full-screen display mode with auto-sized, centered text.
- Orientation lock and brightness/max keep-screen-on logic **ACTIVE**, but **NOT_VERIFIED** on real devices.
- Recent phrase history list with tap-to-select and a Clear History action.

## Feature Status (Summary)

- Input → display flow: **WORKING**.
- Orientation + brightness handling: **ACTIVE**, **NOT_VERIFIED**.
- Auto text-sizing and basic line-wrapping: **ACTIVE**, **NOT_VERIFIED**; edge-case tuning still **STUB_ONLY**.
- Phrase history (local-only, SharedPreferences-backed) + list UI: **WORKING**, **NOT_VERIFIED**.
- Premium customization and gating: **NOT_IMPLEMENTED**.
- Ads / Billing: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NEEDS_ENV**.

See:

- `ROADMAP.md`
- `TODO.md`
- `STARTUP_TRUTH_REPORT.md`
- `docs/` for deeper notes.
