# 🚨 RELEASE-BLOCKING COMPLIANCE WARNING

This repository contains **wired Google Play compliance placeholders**. They are intentionally loud, visible, and easy to replace, but they are **not production compliance**.

Before any Play Console submission, read:

- `docs/GOOGLE_PLAY_COMPLIANCE_PLACEHOLDERS.md`
- `docs/COMPLIANCE_MODULE_INTEGRATION_PLAN.md`
- `backend/google-play-compliance-stubs/README.md`

The intended workflow is to build real modules named:

```text
compliance-account-deletion/
compliance-privacy-policy/
compliance-terms-eula/
compliance-support-page/
compliance-ugc-reporting/
compliance-user-blocking/
compliance-play-billing-rtdn/
compliance-reviewer-seed-data/
```

Then wire them into the existing app/backend placeholder seams and run:

```bash
scripts/verify_google_play_placeholders.sh
```

If that script fails, the repo is **not release-ready**.


# Android Three-App Suite (Source-Only)

Status: **ACTIVE**, multi-module Android suite containing three production-seed MVP apps described in the strategic feasibility report:

- **Free Time Calendar Widget** – visualizes true gaps in a day based on merged calendar events. Home-screen widget + in-app view.
- **Local-First Habit Tracker** – offline-first, anti-subscription habit tracker with local storage and one-time upgrade.
- **Silent Communicator Text Board** – full-screen, high-brightness text board for silent communication in loud/quiet environments.

This repo is designed for **source-only zip handoff** between humans and AIs. It does **not** require GitHub or any cloud VCS to be usable.



## Pop!_OS / Linux CLI Setup

The returned Pop!_OS test run proved Gradle can start, but Android tasks failed before compilation because `local.properties` did not point to an Android SDK. Run this once from the repo root:

```bash
scripts/setup_android_sdk_local_properties.sh
```

Then run the full fail-through report collector:

```bash
scripts/collect_popos_reports.sh
```

The collector writes `reports/*.txt`, including explicit exit codes for every command. Failed builds are useful; do not delete the reports or `build/` folders before sending the zip back for another upgrade pass.

## AI / Developer Continuation Guide

Start with [`docs/AI_NAVIGATION_AND_UPGRADE_PROTOCOL.md`](docs/AI_NAVIGATION_AND_UPGRADE_PROTOCOL.md). It is the canonical handoff map for future AI/dev upgrade passes, including app priority, known blockers, fail-fast rules, schema notes, and the zip continuation workflow.

## High-Level Architecture

- **Root project**: `android-three-app-suite/` (this folder)
  - Gradle multi-module Android project
  - Shared documentation, config examples, helper scripts, and test strategy
- **Apps (Android application modules)**
  - `apps/free-time-calendar-widget` – `com.example.freetimewidget`
  - `apps/local-first-habit-tracker` – `com.example.localfirsthabittracker`
  - `apps/silent-communicator-text-board` – `com.example.silentcommunicatortextboard`
- **Shared**
  - `shared/` – RESERVED for future shared Kotlin/Android modules (**STUB_ONLY**, NOT_IMPLEMENTED). Currently docs-only.

Each app folder under `apps/` also contains its own `settings.gradle.kts`, so it can be opened as a **standalone Gradle project root** and zipped/handed off independently.

## Build & Run Overview

Status: **NOT_VERIFIED** in this environment (Gradle/Android Studio not executed here).

### Prerequisites (contractor / future AI)

- Android Studio (Giraffe / Hedgehog or newer) with:
  - Android Gradle Plugin ~8.2.x or compatible
  - JDK 17 (via Android Studio or system JDK)
- Or a system Gradle install (8.2+), if building via CLI.

### Open in Android Studio

1. Open Android Studio.
2. **File → Open...** and select the `android-three-app-suite` folder.
3. Let Android Studio import the Gradle project and download dependencies.
4. After sync:
   - Set run configuration to one of:
     - `free-time-calendar-widget` (app module)
     - `local-first-habit-tracker`
     - `silent-communicator-text-board`
   - Click **Run**.

Alternatively, you can open any single app folder (for example `apps/silent-communicator-text-board/` or `apps/free-time-calendar-widget/`) directly as a standalone Gradle project root; see each app’s `README.md` for per-app instructions.

### Command-line build (once Gradle wrapper or system Gradle is available)

- Assemble debug APKs:

```bash
# Using system Gradle
gradle :apps:free-time-calendar-widget:assembleDebug
gradle :apps:local-first-habit-tracker:assembleDebug
gradle :apps:silent-communicator-text-board:assembleDebug

# Or, after you generate a Gradle wrapper via `gradle wrapper`:
./gradlew :apps:free-time-calendar-widget:assembleDebug
./gradlew :apps:local-first-habit-tracker:assembleDebug
./gradlew :apps:silent-communicator-text-board:assembleDebug
```

Wrapper JAR and scripts are **NOT_INCLUDED** in this source scaffold to avoid binary noise. See `docs/ANDROID_BUILD_NOTES.md` for how to generate them safely.

## Monetization Model (All Apps)

Shared monetization concept (**ACTIVE**, implementation **STUB_ONLY**, **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NOT_CONFIGURED**):

- Free tier: ad-supported baseline experience.
- Premium tier: one-time IAP at **$1.99** to remove ads and unlock one additional feature per app.
- Billing and ads are **scaffolded only** via:
  - Config placeholders in `config/` and per-app `config/` folders.
  - Stub classes for ad/billing managers inside each app module.

No real AdMob IDs, Billing product IDs, or API keys are included. All such values are placeholders and marked **NEEDS_ENV** and **NEEDS_CONTRACTOR_REVIEW** before release.

## Backend/API

- Current status: **BACKEND_NOT_REQUIRED** and **BACKEND_NOT_CONFIGURED**.
- All three MVPs are designed to work without a backend in v0.1.0.
- If a backend is introduced later (for sync, analytics, or remote config), it must be **per-app only** (each app self-contained, no shared backend across all three), and it should:
  - Live in a separate, clearly documented repo or `backend/` folder for that specific app.
  - Communicate with that app only through well-documented REST/GraphQL endpoints.

See `docs/BACKEND_AND_API_NOTES.md`.

## Compliance & Play Store Notes

Each app includes:

- A dedicated **About / Support / Privacy** entry point (UI + docs) – implementation level varies per app.
- Docs describing:
  - Draft privacy policy URL, terms/support URL, support email (**NEEDS_ENV** / **NOT_CONFIGURED**).
  - Data Safety expectations and permission rationale.

See per-app `docs/COMPLIANCE_NOTES.md` and root `docs/COMPLIANCE_AND_PRIVACY_NOTES.md`.

## Modules & Status Snapshot

High-level truth status for v0.1.0 (details per app):

- **apps/free-time-calendar-widget**
  - Activity + `FreeTimeScreen` UI using mocked busy-interval data to show sample free-time blocks: **WORKING**, **NOT_VERIFIED**.
  - Domain free-time interval-merging algorithm: **WORKING**, **NOT_VERIFIED** (JVM unit tests only).
  - Calendar READ_CALENDAR integration: **STUB_ONLY**, **NOT_VERIFIED**, permissions **NOT_CONFIGURED** beyond Manifest.
  - Home-screen widget provider and layout: **STUB_ONLY**, **NOT_IMPLEMENTED**.
  - Ads / Billing: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NEEDS_ENV**.

- **apps/local-first-habit-tracker**
  - Core Compose UI and navigation between home and basic settings: **WORKING**.
  - Local Room database for habits: **ACTIVE**, with basic list/add/archive flows wired to Room (**WORKING**, **NOT_VERIFIED**); complex analytics and reminders **NOT_IMPLEMENTED**.
  - Reminders/notifications: **NOT_IMPLEMENTED** (scaffolded in docs and TODO only).
  - Ads / Billing hooks: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NEEDS_ENV**.

- **apps/silent-communicator-text-board**
  - Input screen + full-screen display screen in Compose: **WORKING**.
  - Orientation lock, max-brightness, keep-screen-on behavior: **ACTIVE**, **NOT_VERIFIED**.
  - Text-measurement algorithm for auto-sizing, line breaks: **PARTIALLY_IMPLEMENTED**, safe defaults **WORKING**, edge cases **STUB_ONLY**.
  - Phrase history (local-only, SharedPreferences-backed) with list UI and unit tests: **WORKING**, **NOT_VERIFIED**; premium gating and extra analytics **NOT_IMPLEMENTED**.
  - Ads / Billing: **ADS_STUB_ONLY**, **BILLING_STUB_ONLY**, **NEEDS_ENV**.

## Where to Start (Owner / Contractor / Future AI)

1. Read `STARTUP_TRUTH_REPORT.md` in this folder.
2. Read `FINAL_HANDOFF_GUIDE.md` for how to extend or delegate this suite.
3. For a specific app, go to its folder under `apps/` and read:
   - `README.md`
   - `STARTUP_TRUTH_REPORT.md`
   - `TODO.md`
   - `docs/` inside that app.
4. When preparing a distributable source-only zip, follow `docs/SOURCE_ZIP_WORKFLOW.md` and run `scripts/verify_source_zip_contents.sh`.

## Google Play Compliance Placeholder Wiring — PLACEHOLDER_ONLY

A new compliance placeholder layer has been wired into all three Android apps and into `backend/google-play-compliance-stubs/`.

This is **not production compliance yet**. It is an intentional, loud scaffold for the required Play Console surfaces:
privacy policy URL, terms/EULA URL, app support URL, web account deletion URL, account deletion API, UGC report/block API,
Google Play Billing RTDN webhook, and reviewer account seed data.

Read before Play submission:

- `docs/GOOGLE_PLAY_COMPLIANCE_PLACEHOLDERS.md`
- `backend/google-play-compliance-stubs/README.md`

The placeholders intentionally contain `PLACEHOLDER_ONLY`, `REPLACE_WITH`, and `example.com`. That is correct during
development and must be treated as a release blocker. Run:

```bash
scripts/verify_google_play_placeholders.sh
```

That script exits non-zero while placeholders remain.
