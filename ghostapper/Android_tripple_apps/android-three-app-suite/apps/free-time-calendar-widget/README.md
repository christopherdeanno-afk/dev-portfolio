# Free Time Calendar Widget

Status: **ACTIVE**, domain free-time algorithm **WORKING**, calendar ingestion + widget behavior **STUB_ONLY**.

This Android app visualizes **true free time blocks** in a user’s day by merging overlapping calendar events and highlighting gaps. It also provides a home-screen widget (currently stub-only) for quick at-a-glance views.

## Package and IDs (PLACEHOLDER)

- Application ID / namespace: `com.example.freetimewidget` (**STUB_ONLY**, change before release).

## Build & Run

Preferred: open this folder as a **standalone Gradle project root** in Android Studio.
For suite-level context, you may also see the root `README.md` and `docs/ANDROID_BUILD_NOTES.md`.

Steps:

1. In Android Studio, choose `File → Open...` and select this folder (`apps/free-time-calendar-widget`, the one containing `settings.gradle.kts`).
2. Let Gradle sync, then select the `app` run configuration.
3. Run on a device or emulator.
4. For CLI-only environments, see `docs/TEST_PLAN_AND_RUNPOD_NOTES.md`.

Current UI:

- In-app `FreeTimeScreen` showing sample free time blocks computed from mocked busy intervals.
- Calendar provider integration and widget logic are still **STUB_ONLY** and **NOT_CONFIGURED** (sample data only).

## Feature Status

- Core Activity + Compose UI: **WORKING**.
- Calendar READ_CALENDAR integration: **STUB_ONLY**, **NOT_CONFIGURED**, **NOT_VERIFIED**.
- Free time interval-merging algorithm: **WORKING**, **NOT_VERIFIED** (covered by JVM unit tests only).
- Home-screen widget provider: **STUB_ONLY**, **NOT_IMPLEMENTED**.
- Ads / Billing: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NEEDS_ENV**.

See:

- `ROADMAP.md`
- `TODO.md`
- `STARTUP_TRUTH_REPORT.md`
- `docs/` for architecture and compliance notes.
