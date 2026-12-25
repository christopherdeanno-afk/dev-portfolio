# TODO – Free Time Calendar Widget

Status labels: **ACTIVE**, **WORKING**, **STUB_ONLY**, **NOT_CONFIGURED**, **NOT_IMPLEMENTED**, **NEEDS_ENV**, **NEEDS_CONTRACTOR_REVIEW**, **NOT_VERIFIED**.

## High Priority

- [ ] **Wire up Calendar provider access**
  - Implement queries to `CalendarContract.Instances` for today’s events.
  - Handle READ_CALENDAR runtime permission.
  - Status: **NOT_IMPLEMENTED**.

- [x] **Implement interval-merging algorithm**
  - Input: list of (start, end) event intervals.
  - Output: merged busy intervals + derived free blocks.
  - Status: **WORKING**, **NOT_VERIFIED** (logic covered by JVM unit tests only; see `FreeTimeCalculatorTest`).

- [x] **Create in-app free time view**
  - Simple list UI of free blocks (e.g., `10:30–11:15`, `14:00–15:00`).
  - Status: **WORKING**, **NOT_VERIFIED** (uses mocked data; calendar wiring still **NOT_IMPLEMENTED**).

## Widget-Specific

- [ ] **Add widget provider and layout**
  - Minimal widget to show next free block.
  - Status: **STUB_ONLY**.

- [ ] **Handle resize and refresh**
  - Respond to size changes and periodic updates.
  - Status: **NOT_IMPLEMENTED**.

## Monetization & Config

- [ ] Define premium features (themes/layouts/range).
- [ ] Add Billing config placeholders (`config/free-time-config.example.properties`).
- [ ] Integrate Billing and ads in a non-intrusive way.

## Testing

- [x] Add tests for interval-merging logic (JVM-only `FreeTimeCalculatorTest`).
- [ ] Add instrumentation tests validating permission flow.

Update this file as progress is made.
