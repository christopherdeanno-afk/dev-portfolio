# VERSION_RELEASE_NOTES – Silent Communicator Text Board

## 0.1.0 – Initial Module Scaffold

- Created Android application module with Compose UI.
- Implemented input → display flow with orientation/brightness handling.
- Added documentation, config example, and test placeholders.

## 0.2.0 – Auto-Sizing and Phrase History (Current Scaffold)

- Implemented `AutoSizedText` composable with a best-effort text measurement algorithm for the display screen.
- Wired display screen to use auto-sized text instead of a fixed font size.
- Implemented local phrase history using `SimplePhraseHistory` (pure Kotlin) and `PhraseHistoryRepository` (SharedPreferences-backed).
- Added recent-history UI list with tap-to-select and clear-history action on the input screen.
- Added unit tests for `SimplePhraseHistory` behavior.

Pending for a future version:

- Verification and potential refinement of brightness/orientation behavior on real devices.
- Additional tests and tuning for the text measurement algorithm.
