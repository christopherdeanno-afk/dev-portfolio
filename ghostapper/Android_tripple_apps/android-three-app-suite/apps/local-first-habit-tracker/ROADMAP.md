# ROADMAP – Local-First Habit Tracker

Status: **ACTIVE**, version **0.1.0 scaffold**.

## Phase 0 – Local-First Scaffold (This Version)

- App module with basic Compose UI and theme.
- Room database with `Habit` entity and `HabitDao`.
- Documentation, config example, and test placeholders.

## Phase 1 – Core Habit Flows

- Implement screen to list, create, edit, and archive habits. (**PARTIALLY_DONE** – basic list/add/archive flows implemented via `HabitListScreen` and `HabitRepository`; edit/detail views still **NOT_IMPLEMENTED**.)
- Wire UI to Room via simple view model. (**PARTIALLY_DONE** – UI currently talks directly to `HabitRepository`/`HabitDao`; dedicated ViewModel still **NOT_IMPLEMENTED**.)
- Persist completions (e.g., checkmarks per day) and show basic streak counts. (**NOT_IMPLEMENTED**.)

## Phase 2 – Local Backup / Export

- Implement export to JSON file on device.
- Implement import from JSON (with conflict-handling rules).
- Ensure processes are transparent and documented in-app and in docs.

## Phase 3 – Monetization and UX Polish

- Monetization model:
  - Free: basic habit tracking.
  - Premium ($1.99 one-time): advanced analytics views, maybe additional habit categories.
- Integrate Billing (non-consumable product) and optional unobtrusive ads.
- Refine UX to stay minimal and non-bloated.

## Phase 4 – Compliance and Accessibility

- Verify Data Safety forms (local-only data declaration).
- Ensure accessibility and large-text support.
- Prepare localization strategy.
