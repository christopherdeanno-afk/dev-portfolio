# Architecture – Silent Communicator Text Board

Status: **ACTIVE**, input → display flow **WORKING**, auto-sizing and history **WORKING**, edge-case sizing & premium features **NOT_IMPLEMENTED/STUB_ONLY**.

## Layers

- **UI** – Compose screens for input and display.
- **Platform integration** – Orientation and brightness management in `MainActivity`.
- **Future domain layer** – Text measurement algorithm, phrase history.

## Current State

- UI: Two-state flow (input vs display); tap anywhere on display screen to exit.
- Platform: Orientation forced to landscape and screen brightness set to max while in display mode.
- Domain/UI logic:
  - Display screen uses an `AutoSizedText` composable backed by a best-effort text measurement algorithm.
  - Phrase history is maintained via a pure `SimplePhraseHistory` helper and persisted with `PhraseHistoryRepository` (SharedPreferences) and exposed via a list UI.

## Planned Structure (Conceptual)

- `ui/input/` – Input screen and controls (currently lives inside `MainActivity.kt`).
- `ui/display/` – Display screen and sizing logic (currently split between `MainActivity.kt` and `ui/display/AutoSizedText.kt`).
- `data/history/` – Local history persistence (implemented using `SimplePhraseHistory` and `PhraseHistoryRepository`).

If the app grows in complexity, these pieces can be moved into their own packages, but for now they are intentionally kept close together for contractor readability.

All code should stay direct and understandable for contractors.
