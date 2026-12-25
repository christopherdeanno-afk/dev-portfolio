# TODO – Local-First Habit Tracker

Status labels: **ACTIVE**, **WORKING**, **STUB_ONLY**, **NOT_CONFIGURED**, **NOT_IMPLEMENTED**, **NEEDS_ENV**, **NEEDS_CONTRACTOR_REVIEW**, **NOT_VERIFIED**.

## High Priority

- [x] **Habit list UI**
  - Compose-based list of active habits.
  - Ability to add a new habit.
  - Status: **WORKING**, **NOT_VERIFIED** (simple list/add/archive flows via Room).

- [x] **Connect Room to UI**
  - Use a simple `ViewModel` and `Flow` from `HabitDao`.
  - Status: **WORKING**, **NOT_VERIFIED** (UI talks directly to `HabitRepository` and `HabitDao`; no dedicated ViewModel yet).

- [ ] **Completion tracking**
  - Represent daily completions (entity or embedded structure).
  - Show simple streaks and recent history.

## Data Management

- [ ] Define and implement backup/export format (probably JSON).
- [ ] Implement export/import flows.

## Monetization & Config

- [ ] Decide premium feature set for $1.99 unlock.
- [ ] Integrate Billing and optional ads.
- [ ] Fill `config/local-first-config.example.properties` placeholders.

## Testing

- [ ] Add DAO tests for `HabitDao`.
- [ ] Add ViewModel tests when UI/logic is in place.

Update this TODO as work is completed.
