# VERSION_RELEASE_NOTES – Free Time Calendar Widget

## 0.1.0 – Initial Module Scaffold

- Created Android application module with Compose UI.
- Declared READ_CALENDAR permission in manifest (behavior not implemented yet).
- Added basic tests and documentation skeleton.

## 0.2.0 – Free-Time Core & Sample UI

- Implemented `FreeTimeCalculator` interval-merging domain logic with JVM unit tests (`FreeTimeCalculatorTest`).
- Added `FreeTimeScreen` Compose UI showing sample free time blocks using mocked data, wired into `MainActivity`.
- Introduced `CalendarRepository` skeleton (**STUB_ONLY**) for future `CalendarContract` integration.
- Updated docs and TODOs to reflect the implemented domain logic; calendar ingestion and widget remain **STUB_ONLY** / **NOT_IMPLEMENTED**.

Next version should document:

- Implementation of calendar ingestion.
- Free time computation and widget rollout.
