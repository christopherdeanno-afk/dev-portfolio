# Tests – Free Time Calendar Widget

Status: **PARTIALLY_IMPLEMENTED** – domain free-time tests **WORKING**, instrumentation/widget tests **STUB_ONLY**.

- Unit tests live under `src/test/java/com/example/freetimewidget/`.
- Instrumentation tests live under `src/androidTest/java/com/example/freetimewidget/`.

Current coverage:

- `FreeTimeCalculatorTest` exercises the interval-merging and free-time gap calculation logic on JVM.

Future tests to add:

- Permission handling tests (instrumentation) for READ_CALENDAR.
- Widget behavior tests (where practical).
