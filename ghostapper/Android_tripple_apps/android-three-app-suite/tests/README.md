# Tests – Android Three-App Suite

Status: **ACTIVE**, coverage **STUB_ONLY**.

## Test Locations

- Root-level test utilities or shared tests (if any in future) live under this folder.
- Per-app tests live inside each app module:
  - `apps/free-time-calendar-widget/src/test` and `src/androidTest`
  - `apps/local-first-habit-tracker/src/test` and `src/androidTest`
  - `apps/silent-communicator-text-board/src/test` and `src/androidTest`

## Expectations

- Add unit tests for core logic (interval merging, DAOs, text measurement) as features are implemented.
- Keep tests simple and focused; this project prioritizes clarity and honesty over exhaustive coverage.
