# Architecture – Local-First Habit Tracker

Status: **ACTIVE**, DB scaffold **WORKING**, UI flows **NOT_IMPLEMENTED**.

## Layers

- **Data** – Room database (`HabitDatabase`) and `HabitDao`.
- **Domain** – Habit operations and streak calculations (future).
- **UI** – Compose screens for listing and editing habits.

## Current State

- Data layer: `Habit`, `HabitDao`, and `HabitDatabase` are defined.
- UI layer: Single Activity with a stubbed home/settings toggle.
- Domain layer: Not yet separated; logic will live near data/UI for now.

## Planned Structure

- `data/` – entities, DAO, database, backup helpers.
- `ui/home/` – habit list and creation UIs.
- `ui/settings/` – backup/export and configuration.

All code should remain simple and explicit for contractor readability.
