# AI Navigation and Upgrade Protocol

Status: **ACTIVE_HANDOFF_DOC**  
Last updated: **2026-05-04**  
Purpose: give the next AI/developer enough repository context to continue development without rediscovering structure, intent, risks, or current implementation seams.

## 🚨 Mandatory compliance-placeholder protocol for every future AI pass

Before making claims about Play readiness, every AI/dev must inspect:

- `docs/GOOGLE_PLAY_COMPLIANCE_PLACEHOLDERS.md`
- `docs/COMPLIANCE_MODULE_INTEGRATION_PLAN.md`
- `backend/google-play-compliance-stubs/README.md`
- every app's `PlayCompliancePlaceholders.kt`

Current status is **PLACEHOLDER_ONLY / WIRED_BUT_NOT_IMPLEMENTED**.

The placeholders are deliberately wired into app settings/config/backend contracts so real modules can be dropped in later. Do **not** mislabel this as production compliance.

Future real modules should be integrated under these names:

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

A future AI/dev may only mark a compliance area as complete when:

1. real app UI calls the real implementation,
2. the backend route/deployment exists where required,
3. database migrations/seed data exist where required,
4. production URLs return HTTP 200,
5. visible failure states exist,
6. placeholder markers are removed,
7. `scripts/verify_google_play_placeholders.sh` passes,
8. `scripts/collect_popos_reports.sh` has been rerun.

Do not create fake compliance buttons. A button that only shows a toast is not account deletion, not reporting, not blocking, and not billing reconciliation.


## Project mission

This repository is a source-only Android suite containing three small apps that are intended to become real, useful Android apps, not throwaway demos. The current strategic priority is to ship at least one app that can earn real users quickly, while keeping the codebase honest, fail-fast, and easy for future AI/dev passes to improve.

Priority order for launch work:

1. `apps/silent-communicator-text-board` — closest to launch because it has no backend, no account system, no dangerous permissions, and a clear utility loop.
2. `apps/local-first-habit-tracker` — now has persistent habits and same-day completion/check-ins; needs product differentiation and polish.
3. `apps/free-time-calendar-widget` — useful idea but higher implementation and Play policy risk because real calendar access and home-screen widget behavior are still not wired.

## Repository map

```text
android-three-app-suite/
├── README.md
├── docs/
│   ├── AI_NAVIGATION_AND_UPGRADE_PROTOCOL.md  <-- this file
│   ├── ARCHITECTURE_OVERVIEW.md
│   ├── ANDROID_BUILD_NOTES.md
│   ├── BACKEND_AND_API_NOTES.md
│   ├── COMPLIANCE_AND_PRIVACY_NOTES.md
│   ├── SOURCE_ZIP_WORKFLOW.md
│   └── STRATEGIC_FEASIBILITY_AND_MARKET_ANALYSIS.md
├── scripts/
│   ├── build_all_debug.sh
│   ├── run_all_tests.sh
│   ├── generate_file_tree.sh
│   └── verify_source_zip_contents.sh
├── apps/
│   ├── silent-communicator-text-board/
│   ├── local-first-habit-tracker/
│   └── free-time-calendar-widget/
├── shared/
│   └── README.md
└── tests/
    └── README.md
```

Each app can be opened as part of the root Gradle multi-module project or independently from its own app folder.

## Non-negotiable engineering rules for future passes

- Prefer real, wired improvements over placeholder text.
- If a placeholder is unavoidable, mark it with an explicit status token such as `STUB_ONLY`, `NOT_CONFIGURED`, `NEEDS_ENV`, or `NOT_VERIFIED`, and document exactly what must replace it.
- Do not swallow failures. Repository and persistence layers should throw or return explicit errors. Terminal scripts should use `set -Eeuo pipefail`.
- Do not silently skip build/test commands. If a command cannot run because the environment lacks Android SDK, network, Gradle distribution, or credentials, record the exact command and exact failure.
- Keep source zips reproducible: update `FILE_TREE.txt` after structural changes and include a change report.
- Avoid adding backend/account complexity until a working local app proves user demand.

## Build/test status from this pass

Attempted from root:

```bash
cd android-three-app-suite
./gradlew test --no-daemon
```

Result: **BLOCKED_BY_ENVIRONMENT**. The wrapper attempted to download Gradle 8.4 from `services.gradle.org`, but this execution environment has no outbound network access, causing `java.net.UnknownHostException: services.gradle.org`.

This does not prove the project fails to build. It proves the current container cannot fetch the Gradle distribution. The next environment should run the same command with network access or a preinstalled Gradle distribution.

## App 1: Silent Communicator Text Board

Path: `apps/silent-communicator-text-board`

### Current purpose

Full-screen text board for communication in noisy places, quiet places, across a room, at events, in cars, in medical/assistive moments, or anytime speech is hard.

### Current implementation

- Compose `MainActivity`.
- Input screen with text entry, display button, recent phrase history, clear history.
- Display screen uses `AutoSizedText`.
- Display mode tries to force landscape, keep screen on, and max brightness.
- Phrase history stored locally in `SharedPreferences`.
- History persistence now uses `commit()` and throws with `check(...)` if saving/clearing fails.
- JVM tests exist for pure phrase history behavior.

### Most important next work

- Real-device test brightness/orientation restore behavior.
- Add quick preset phrase chips such as "YES", "NO", "HELP", "THANK YOU", "ONE MOMENT".
- Add optional high-contrast theme toggle.
- Add privacy-safe Play Store copy and screenshots.
- Replace `com.example.silentcommunicatortextboard` with a real package id before release.
- Add release signing config outside source control.

### Known risks

- Orientation locking behavior can vary by device/windowing mode.
- Brightness override can be ignored by some OEMs or settings.
- UI still needs accessibility testing with large fonts and TalkBack.

## App 2: Local-First Habit Tracker

Path: `apps/local-first-habit-tracker`

### Current purpose

A local-only habit tracker that avoids subscriptions and accounts. User can add habits, mark today's completion, undo today's completion, and archive habits.

### Current implementation

- Compose UI in `HabitListScreen`.
- Room database `habit_tracker.db`.
- `Habit` table for habit definitions.
- `HabitCheckIn` table for one completion per habit per local calendar day.
- Unique index on `(habit_id, date_epoch_day)` prevents duplicate completions for the same habit/day.
- Repository methods fail fast for invalid blank names or unsaved habit ids.
- Active habits and today's check-ins are observed with Flow.

### Database schema

```text
habits
- id INTEGER PRIMARY KEY AUTOINCREMENT
- name TEXT NOT NULL
- description TEXT NOT NULL
- is_archived INTEGER NOT NULL
- created_at INTEGER NOT NULL

habit_check_ins
- id INTEGER PRIMARY KEY AUTOINCREMENT
- habit_id INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE
- date_epoch_day INTEGER NOT NULL
- created_at INTEGER NOT NULL

indices
- habit_check_ins(habit_id)
- UNIQUE habit_check_ins(habit_id, date_epoch_day)
```

### Most important next work

- Replace destructive migration with explicit Room migrations before any public release.
- Add streak computation in a pure Kotlin domain class with JVM tests.
- Add habit frequency settings: daily, weekdays, x-times-per-week.
- Add edit habit name/description.
- Add local export/import before monetization.
- Create a distinctive angle; generic habit trackers are crowded.

### Known risks

- `fallbackToDestructiveMigration()` is acceptable only pre-launch. After users install, destructive migration would erase their data.
- Current `today` value is captured when the screen composition is created; if the app stays open across midnight, it will not roll over until recomposition/restart logic is added.
- No notification/reminder permission flow exists.

## App 3: Free Time Calendar Widget

Path: `apps/free-time-calendar-widget`

### Current purpose

Show real gaps/free blocks in a day after merging busy calendar events.

### Current implementation

- Pure `FreeTimeCalculator` domain logic.
- JVM tests for interval merging, clamping, empty days, and minimum free duration filtering.
- Compose screen displays sample/mock busy blocks.
- Real calendar access is not implemented.
- Home-screen widget is not implemented.

### Most important next work

- Add `CalendarContract` read implementation behind a repository.
- Add runtime permission request flow for calendar read access.
- Add a home-screen widget implementation after the in-app calendar flow works.
- Add clear privacy copy explaining calendar data is processed locally.
- Add tests for all-day events, multiple calendars, timezone edges, and recurring event expansion.

### Known risks

- Calendar permission increases Play review and user trust burden.
- Calendar event edge cases are numerous: all-day, recurring, overlapping, timezone shifts, declined meetings, hidden calendars.
- Android widgets add lifecycle complexity and background update constraints.

## Suite-wide release checklist

Before any Play Store release:

```text
[ ] Replace every com.example.* applicationId and namespace.
[ ] Replace temporary app names and icons.
[ ] Add release signing config using secrets outside source control.
[ ] Run ./gradlew test and assembleDebug for all modules.
[ ] Run release build locally or in CI.
[ ] Remove or explicitly justify every STUB_ONLY/NOT_CONFIGURED release blocker.
[ ] Create privacy policy/support URL.
[ ] Prepare store listing copy and screenshots.
[ ] Test on at least one physical Android device.
[ ] Add crash reporting only if privacy policy and consent posture are clear.
```

## How to continue the zip handoff loop

1. Extract the latest zip.
2. Read this file first.
3. Run `scripts/generate_file_tree.sh`.
4. Run `scripts/run_all_tests.sh`.
5. Make the smallest real upgrade that moves one app closer to release.
6. Update docs and `FILE_TREE.txt`.
7. Zip the full source folder.
8. Include a change report with exact commands run and failures observed.


## Upgrade Pass 2026-05-04B: Pop!_OS Test Result Findings

Input zip: `Android_three_app_suite_V2_TESTED_RESULTS_POPOS.zip`.

Observed reports:

- `./gradlew tasks --all --no-daemon` succeeded.
- `./gradlew buildEnvironment --no-daemon` succeeded.
- `clean build`, `test`, `lint`, `assembleDebug`, and `connectedAndroidTest` all failed before compilation because Gradle could not locate the Android SDK.
- Exact root cause: missing `local.properties` with `sdk.dir=...`, and no usable `ANDROID_HOME`/`ANDROID_SDK_ROOT` was visible to Gradle.

Remediation added:

- `scripts/setup_android_sdk_local_properties.sh` detects a local Android SDK and writes `local.properties`.
- `scripts/collect_popos_reports.sh` captures environment, SDK state, Gradle tasks, build/test/lint results, APK paths, and manual smoke-test notes with explicit exit codes.
- `docs/ANDROID_BUILD_NOTES.md` and `README.md` now document the Pop!_OS flow.

Functional development added in the same pass:

- Free Time Calendar Widget now has a real `CalendarContract.Instances` reader instead of a fake sample-only screen.
- The app asks for `READ_CALENDAR`, refuses to show fake availability without permission, and displays user-visible errors when calendar reads fail.
- Free-time computation still uses local-only data and no backend.

Next validation target:

1. Run `scripts/setup_android_sdk_local_properties.sh`.
2. If it fails with missing API 34, install Android SDK Platform 34.
3. Run `scripts/collect_popos_reports.sh`.
4. Zip the whole repo, preserving `reports/` and `build/`.


## 2026-05-04C Continuation Notes

The API 34 Pop!_OS report confirmed that SDK discovery is now working and Android platform 34 is installed on the test machine. The next build layer exposed two actionable issues:

- Silent Communicator had a bad Compose import for `Constraints`; fixed by using `androidx.compose.ui.unit.Constraints`.
- Local-First Habit Tracker used KAPT for Room and failed under the tester's JDK 21 with a Javac module access error; fixed by migrating Room compiler wiring from KAPT to KSP.

The next AI/dev pass should inspect `reports/clean_build.txt`, `reports/unit_tests.txt`, `reports/lint.txt`, and `reports/assemble_debug.txt` from the next returned zip. Do not spend time on `connectedAndroidTest` failures unless `adb devices` shows at least one attached device in `device` state.

Fail-fast policy remains:

- No swallowed Gradle failures.
- No hidden SDK fallbacks.
- No fake app behavior where real device data or persistence is required.
- Every command used for validation must write an explicit exit code into `reports/`.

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
