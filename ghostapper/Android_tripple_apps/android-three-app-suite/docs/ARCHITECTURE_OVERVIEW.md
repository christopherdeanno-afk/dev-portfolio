# Architecture Overview – Android Three-App Suite

Status: **ACTIVE**, high-level docs **WORKING**, implementation **PARTIALLY_IMPLEMENTED**.

## Modules

- Root project: `android-three-app-suite`
- App modules (Android application modules):
  - `:apps:free-time-calendar-widget`
  - `:apps:local-first-habit-tracker`
  - `:apps:silent-communicator-text-board`
- Shared code:
  - `shared/` – currently **STUB_ONLY**, reserved for future Kotlin modules.

## Tech Stack

- Language: Kotlin
- UI: Jetpack Compose + Material 3
- Min SDK: 24 (Android 7.0)
- Target/Compile SDK: 34 (subject to contractor update)
- Build tools: Android Gradle Plugin ~8.2.x, Kotlin ~1.9.x

## Per-App Overview

- **Free Time Calendar Widget**
  - Home-screen widget plus in-app view.
  - Reads calendar events (READ_CALENDAR) and computes free-time intervals.
  - MVP widget logic and interval-merging: **STUB_ONLY**.

- **Local-First Habit Tracker**
  - Local Room database for habits.
  - No login, no cloud sync, no subscriptions.
  - DB scaffolding: **ACTIVE**, basic structures present, advanced analytics **NOT_IMPLEMENTED**.

- **Silent Communicator Text Board**
  - Single main screen + full-screen display state.
  - Orientation lock, brightness override, and text auto-size logic.
  - Text measurement algorithm: **PARTIALLY_IMPLEMENTED**, needs device verification.

## Future Shared Modules

If code duplication emerges (e.g., theming, billing wrappers), create:

- `shared/ui-theme` – shared Compose theme & components.
- `shared/monetization` – billing/ads abstractions.

Status: **NOT_IMPLEMENTED**, reserved only.
