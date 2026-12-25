# Architecture – Free Time Calendar Widget

Status: **ACTIVE**, implementation **PARTIALLY_IMPLEMENTED**.

## Planned Layers

- **UI (Compose)** – Activity and future widget configuration screen.
- **Domain** – Interval-merging and free-time calculation.
- **Data** – Calendar provider access + optional caching.

## Current State

- UI layer: Activity + `FreeTimeScreen` showing sample free-time blocks computed from mocked data (**WORKING**, **NOT_VERIFIED**).
- Domain layer: `FreeTimeCalculator` interval-merging logic **WORKING**, covered by JVM unit tests (`FreeTimeCalculatorTest`).
- Data layer: `CalendarRepository` exists but returns no real data yet (**STUB_ONLY**, **NOT_IMPLEMENTED**).

## Key Components & Future Work

- `data/CalendarRepository.kt` – stub-only skeleton to be wired to `CalendarContract`.
- `domain/FreeTimeCalculator.kt` – pure Kotlin domain logic, unit-tested.
- `ui/screens/FreeTimeScreen.kt` – in-app list view of free blocks using mocked data.

Each piece should be unit-tested where reasonable.
