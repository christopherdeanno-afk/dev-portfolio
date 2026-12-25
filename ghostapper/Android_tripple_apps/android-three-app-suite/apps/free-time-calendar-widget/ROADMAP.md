# ROADMAP – Free Time Calendar Widget

Status: **ACTIVE**, version **0.1.0 scaffold**.

## Phase 0 – Scaffold (This Version)

- Android app module with working Activity and Compose UI.
- Manifest with READ_CALENDAR permission declared.
- Docs, config examples, and tests placeholders.

## Phase 1 – Core Calendar Logic

- Implement calendar ingestion via `CalendarContract.Instances`. (**NOT_IMPLEMENTED**; see `CalendarRepository` skeleton.)
- Implement interval-merging algorithm to produce non-overlapping busy blocks. (**DONE** in `FreeTimeCalculator` + `FreeTimeCalculatorTest`.)
- Derive free time gaps between blocks. (**DONE** in `FreeTimeCalculator`.)
- Add simple list UI showing free blocks for “today”. (**DONE** as sample free-time view using mocked data in `FreeTimeScreen`.)

## Phase 2 – Widget Implementation

- Implement home-screen widget provider and layout.
- Display upcoming free blocks on the widget.
- Provide tap action from widget → in-app detailed view.

## Phase 3 – Monetization and Polish

- Monetization model:
  - Free: baseline widget + default theme.
  - Premium ($1.99 one-time): additional themes/layouts and possibly “tomorrow/next 7 days” views.
- Integrate Billing (one-time purchase) and banner ads where appropriate.
- Improve UX, onboarding, and accessibility.

## Phase 4 – Compliance & Optimization

- Finalize Data Safety declarations for READ_CALENDAR.
- Optimize querying to avoid excessive battery / performance cost.
- Add basic tests for interval-merging and permission flows.
