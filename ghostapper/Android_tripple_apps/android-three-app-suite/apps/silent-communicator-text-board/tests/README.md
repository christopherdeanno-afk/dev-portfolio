# Tests – Silent Communicator Text Board

Status: **PARTIALLY_IMPLEMENTED** – phrase-history tests **WORKING**, text measurement & UI tests **STUB_ONLY**.

- Unit tests live under `src/test/java/com/example/silentcommunicatortextboard/`.
- Instrumentation tests live under `src/androidTest/java/com/example/silentcommunicatortextboard/`.

Current coverage:

- `SimplePhraseHistoryTest` exercises the phrase-history list behavior (ordering, truncation, deduplication).

Future tests to add:

- Text measurement and line-breaking tests around `AutoSizedText`.
- Input → display → back navigation tests.
