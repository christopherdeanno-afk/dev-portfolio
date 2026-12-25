# Monetization Notes – Silent Communicator Text Board

Status: **ACTIVE**, implementation **STUB_ONLY**, **NOT_CONFIGURED**, **NEEDS_ENV**.

## Model

- Free tier: core input → display functionality, white-on-black high-contrast style.
- Premium tier ($1.99 one-time): color customization and phrase history.

## Technical Plan (Future)

- Use Google Play Billing with a single non-consumable product.
- Ads:
  - Optional banner ads on input screen.
  - **Never** show ads during full-screen display state.

## Current Premium Structure in Code (STUB_ONLY)

- `FeatureConfig` object defines:
  - `IS_PREMIUM` (currently hardcoded to `false`).
  - `FREE_HISTORY_MAX` vs `PREMIUM_HISTORY_MAX`.
  - `effectiveHistoryMax` used when adding phrases to history.
- This provides a clear place to wire real billing later without scattering premium checks.
- Color themes and any other premium-only behavior are **NOT_IMPLEMENTED** yet.

Config placeholders will live in `config/silent-board-config.example.properties` and must be reviewed before any real billing/ads are enabled.
