# STARTUP_TRUTH_REPORT – Free Time Calendar Widget

## What Is Real

- Android app module with:
  - `build.gradle.kts` using Compose + Material 3.
  - `AndroidManifest.xml` declaring READ_CALENDAR (behavior not yet implemented).
  - `MainActivity` plus `FreeTimeScreen` Compose UI showing sample free time blocks.
  - Domain `FreeTimeCalculator` interval-merging logic with JVM unit tests (`FreeTimeCalculatorTest`).
  - Basic unit and instrumentation tests (including domain-level free-time tests on JVM).

## What Is Stub-Only / Not Configured

- Calendar provider access (querying real calendar events): **STUB_ONLY**, **NOT_IMPLEMENTED**.
- Widget provider and layout: **STUB_ONLY**.
- Ads and Billing: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NEEDS_ENV**.
- Real app ID and branding: **STUB_ONLY** (`com.example.freetimewidget`).

## Verification Status

- Build: **NOT_VERIFIED** in this environment.
- Runtime behavior: **NOT_VERIFIED** on devices/emulators.

Contractor or future AI should update this file after:

- Successful Gradle sync.
- Successful debug build and install.
- Basic manual test of the Activity and, later, the widget.
