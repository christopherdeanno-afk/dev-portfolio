# Local-First Habit Tracker

Status: **ACTIVE**, core scaffold **WORKING**, full habit flows **PARTIALLY_IMPLEMENTED** / **NOT_IMPLEMENTED**.

This app is a **local-first, anti-subscription** habit tracker. All data is stored on-device using Room; there is no account system or cloud sync in the MVP.

## Package and IDs (PLACEHOLDER)

- Application ID / namespace: `com.example.localfirsthabittracker` (**STUB_ONLY**, change before release).

## Build & Run

Preferred: open this folder as a **standalone Gradle project root** in Android Studio.

Steps:

1. In Android Studio, choose `File → Open...` and select this folder (`apps/local-first-habit-tracker`, the one containing `settings.gradle.kts`).
2. Let Gradle sync, then select the `app` run configuration.
3. Run on a device or emulator.

For CLI-only environments, you can run from this folder:

```bash
scripts/build_debug.sh
scripts/run_tests.sh
```

Current UI:

- Simple two-state UI (home vs settings) in Compose, proving the Activity and theme work.

## Storage Architecture

- `Room` database defined via `HabitDatabase`.
- `Habit` entity and `HabitDao` for basic CRUD operations.
- No advanced analytics or reminders yet.

## Feature Status (Summary)

- Room database + DAO scaffold: **ACTIVE**, expected baseline **WORKING**, **NOT_VERIFIED**.
- Habit list UI and CRUD flows: **NOT_IMPLEMENTED** (UI stub only).
- Reminders/notifications: **NOT_IMPLEMENTED**.
- Export/import of local data: **NOT_IMPLEMENTED**.
- Ads / Billing hooks: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NEEDS_ENV**.

See:

- `ROADMAP.md`
- `TODO.md`
- `STARTUP_TRUTH_REPORT.md`
- `docs/` for deeper notes.
