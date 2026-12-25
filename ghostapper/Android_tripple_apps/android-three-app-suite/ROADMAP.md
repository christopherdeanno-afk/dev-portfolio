# Suite ROADMAP

Status: **ACTIVE**. Version: **0.1.0 (initial scaffold)**.

This roadmap covers the **entire three-app suite**. Each app also maintains its own `ROADMAP.md` with app-specific phases.

---

## Phase 0 – Multi-App Scaffold (THIS VERSION)

Status: **COMPLETED**, but **NOT_VERIFIED** by running Gradle in this environment.

- **WORKING**: Multi-module Gradle structure with three Android application modules.
- **WORKING**: Root docs, config examples, and scripts for source-only workflow.
- **WORKING**: Minimal Compose UI and Activity entry points for each app.
- **STUB_ONLY**: Ads/Billing integrations and some advanced algorithms.

Deliverable: A contractor/AI-friendly source scaffold suitable as a starting point for production-seed apps.

---

## Phase 1 – Solid MVP for Each App

Status: **ACTIVE**, **NOT_IMPLEMENTED**.

### 1A – Silent Communicator Text Board (fastest path to market)

- Harden text measurement and layout algorithm.
- Verify orientation lock, brightness override, and keep-screen-on behavior on real devices.
- Implement premium color themes and phrase history persistence.
- Wire up Billing (one-time $1.99) and ads (banner on input screen only).
- Complete privacy/terms/support content; finalize Data Safety form.

### 1B – Local-First Habit Tracker

- Finalize Room schema for habits and completions.
- Build core habit creation, edit, archive, and completion flows.
- Implement streak and basic analytics views.
- Add robust offline backup/export strategy (e.g., JSON export to local storage).
- Wire up Billing (one-time $1.99) and ads in free tier.

### 1C – Free Time Calendar Widget

- Implement READ_CALENDAR-based event ingestion with proper runtime permissions.
- Implement interval-merging algorithm and generation of true free-time blocks.
- Render free time blocks in app UI and home-screen widget.
- Carefully validate Data Safety and calendar-permission disclosures.
- Wire up monetization (e.g., premium color themes, more widget layouts).

---

## Phase 2 – Polish, UX, and Compliance

Status: **NOT_IMPLEMENTED**.

- Add high-quality theming and iconography across all apps.
- Add onboarding flows to clarify value and data usage.
- Localize core UX copy into at least 1–2 additional languages.
- Harden error handling, logging strategy, and crash reporting (Sentry/Firebase, if added later).
- Conduct accessibility audit (WCAG) and support large font sizes and talkback.

---

## Phase 3 – Growth and Experiments

Status: **NOT_IMPLEMENTED**.

- Experiment with cross-promotion between the three apps.
- Add optional backend for analytics and remote feature flags (if needed).
- Evaluate pricing and conversion funnels; A/B test paywall copy.
- Evaluate expansion to iOS or web where appropriate.

---

## Phase 4 – Maintenance and Governance

Status: **NOT_IMPLEMENTED**.

- Define release cadence and versioning policy.
- Maintain `VERSION_RELEASE_NOTES.md` per suite and per app.
- Define support SLAs and responsible parties.
- Periodically review Google Play policy changes and update compliance docs.
