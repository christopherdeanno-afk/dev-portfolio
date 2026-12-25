# VERSION_RELEASE_NOTES – Local-First Habit Tracker

## 0.1.0 – Initial Module Scaffold

- Created Android application module with Compose UI.
- Added Room-based `Habit` entity, `HabitDao`, and `HabitDatabase`.
- Added basic documentation and test placeholders.

## 0.2.0 – Minimal Habit List/Add/Archive Flow

- Introduced `HabitRepository` on top of `HabitDao`.
- Added `HabitListScreen` Compose UI with a basic list of active habits and an inline "add habit" field.
- Wired `HabitListScreen` into `HabitTrackerAppRoot` as the home view, leaving settings as a stub-only screen.
- Implemented simple archive behavior for habits (sets `is_archived` via DAO).
- Updated docs (README, TODO, ROADMAP, truth reports, and test plan) to reflect these baseline flows as **WORKING**, **NOT_VERIFIED**.

Next version should describe:

- Implementation of habit list and CRUD flows.
- Integration of Room with UI.
- Backup/export functionality.
