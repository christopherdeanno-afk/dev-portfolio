# FINAL_HANDOFF_GUIDE – Free Time Calendar Widget

## For New Developer / AI

1. Open **this folder** (`apps/free-time-calendar-widget`, containing `settings.gradle.kts`) as a **standalone Gradle project root** in Android Studio.
2. Optionally skim the root suite docs for context, but treat this folder as self-contained.
3. Read:
   - `README.md`
   - `ROADMAP.md`
   - `TODO.md`
   - `STARTUP_TRUTH_REPORT.md`
   - `docs/` (architecture, compliance, monetization).

## What to Implement Next

- Calendar ingestion wired into `CalendarRepository` using `CalendarContract`, with tests where practical.
- Integration of real calendar data with the existing `FreeTimeCalculator` free-time computation and `FreeTimeScreen` UI.
- Widget provider and layout.
- Monetization features (themes/layouts) after core value is solid.

## Source-Only Zip Notes

This folder is a **self-contained Android app project**. You can zip **just** `apps/free-time-calendar-widget/` (excluding build artifacts, `.gradle`, `.idea`, and SDK/NDK caches) and hand it off independently.

For general source-only zip guidelines, you may also consult the root `docs/SOURCE_ZIP_WORKFLOW.md`, but there is no shared backend or build dependency on the other apps.
