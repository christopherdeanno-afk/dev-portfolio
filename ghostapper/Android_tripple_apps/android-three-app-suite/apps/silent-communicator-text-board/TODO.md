# TODO – Silent Communicator Text Board

Status labels: **ACTIVE**, **WORKING**, **STUB_ONLY**, **NOT_CONFIGURED**, **NOT_IMPLEMENTED**, **NEEDS_ENV**, **NEEDS_CONTRACTOR_REVIEW**, **NOT_VERIFIED**.

## High Priority

- [ ] **Verify display behavior on devices**
  - Orientation lock, brightness max, and keep-screen-on.
  - Status: **ACTIVE**, **NOT_VERIFIED**.

- [ ] **Implement advanced text measurement**
  - Algorithm to auto-size text and insert line breaks.
  - Handle edge cases (short/long strings) without clipping.
  - Status: **ACTIVE**, initial implementation **WORKING**, **NOT_VERIFIED**; edge-case tuning **STUB_ONLY**.

- [ ] **Phrase history**
  - Local-only storage of frequently used phrases.
  - Simple list with tap-to-select and re-display.
  - Status: **WORKING**, **NOT_VERIFIED** (SharedPreferences-backed + UI); further UX polish **STUB_ONLY**.

## Premium & Monetization

- [ ] Define which features belong to premium tier (themes, history length, etc.).
- [ ] Integrate Google Play Billing with one-time $1.99 product.
- [ ] Configure ads only on input screen (never during full-screen display).

## Testing

- [ ] Add tests around text sizing/measurement algorithm (currently only phrase-history logic has unit tests).
- [ ] Add simple UI tests for input → display → back flow.

Update this list as tasks are completed.
