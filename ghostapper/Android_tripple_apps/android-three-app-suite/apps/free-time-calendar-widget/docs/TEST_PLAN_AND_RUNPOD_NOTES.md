# TEST PLAN & RUNPOD NOTES – Free Time Calendar Widget

Status: **ACTIVE**, document **WORKING**. Domain free-time algorithm **WORKING** (JVM tests only), calendar ingestion + widget **STUB_ONLY/NOT_IMPLEMENTED**, actual device/RunPod validation **NOT_VERIFIED**.

This file tells a contractor (or RunPod/Docker environment) what to run, what to look for, and where to record results for **this app only**.

---

## 1. Environments

### 1.1 Local Android Studio

- Android Studio Giraffe/Hedgehog or newer.
- Android SDK with API 34.
- JDK 17.

Open **this folder as the project root**:

1. `File → Open...` in Android Studio.
2. Select `apps/free-time-calendar-widget/` (the folder containing `settings.gradle.kts`).
3. Let Gradle sync.

### 1.2 RunPod / Docker (CLI-focused)

Use an image with:

- Linux.
- JDK 17.
- Gradle 8.2+ (if wrapper is not present yet).
- Android SDK + build tools supporting compileSdk 34 and AGP ~8.2.x.

Mount or copy the `free-time-calendar-widget/` folder into the container, e.g. (template only):

```bash
docker run --rm -it \
  -v /workspace/free-time-calendar-widget:/workspace/free-time-calendar-widget \
  -w /workspace/free-time-calendar-widget \
  your-android-image:latest \
  bash
```

Inside the container, follow the CLI commands below.

---

## 2. Commands to Run (This App Only)

From the **app root folder** `apps/free-time-calendar-widget/` (or the mounted equivalent):

```bash
# If/when Gradle wrapper exists:
./gradlew assembleDebug
./gradlew test

# If using system Gradle and no wrapper yet:
gradle assembleDebug
gradle test
```

Record whether each command succeeds or fails and any errors.

Where to record:

- Section 4 (*Build & Unit Test Results*) of this file.
- Update `STARTUP_TRUTH_REPORT.md` with what is now VERIFIED.

---

## 3. Manual Device / Emulator Test Plan (Current Scaffold)

**Important:** Domain free-time logic is implemented and used to render sample free-time blocks in the app, but calendar ingestion & widget behavior remain **NOT_IMPLEMENTED** and clearly marked **STUB_ONLY**. The current UI uses mocked calendar data only.

### 3.1 Basic Launch Test

1. Install the debug APK built from this project.
2. Launch **Free Time Calendar Widget** on a device/emulator.
3. Verify:
   - App launches without crashing.
   - In-app `FreeTimeScreen` appears, showing a list of sample free-time blocks and an explanatory note about mocked data (see `README.md`).
   - No unexpected permission prompts appear yet (READ_CALENDAR is declared but runtime access is not yet implemented).

### 3.2 Permissions Sanity Check (Pre-Logic)

1. Navigate to the app’s system settings on the device.
2. Verify that READ_CALENDAR permission is either:
   - Not yet requested at runtime, or
   - Requested only when you add such logic (future work).

This is to establish a baseline before real calendar access is implemented.

### 3.3 Domain Free-Time Logic (JVM Sanity Scenarios)

These scenarios are covered by `FreeTimeCalculatorTest` and can be mirrored conceptually when reasoning about behavior:

- **Scenario A – No busy events**: expect one free block covering the whole configured day range.
- **Scenario B – Overlapping morning meetings**: events at 09:00–10:00 and 09:30–11:00 should merge into a single busy 09:00–11:00 block, with free blocks before/after within the day.
- **Scenario C – Short gaps filtered by `minFreeMinutes`**: when two events are separated by a 5-minute gap and `minFreeMinutes` is 30, that gap should *not* appear as a free block.

If any of these behaviors change, update the tests and this document accordingly.

---

## 4. Build & Unit Test Results (TO BE FILLED BY CONTRACTOR)

Append logs here, do not delete old ones.

Example format:

```text
[DATE] [ENVIRONMENT]
Command: ./gradlew assembleDebug
Result: SUCCESS / FAILURE
Notes: (SDK versions, warnings, etc.)

Command: ./gradlew test
Result: SUCCESS / FAILURE
Notes: (tests run, failures, etc.)
```

- [ ] TODO: No runs recorded yet.

---

## 5. Manual Test Findings (TO BE FILLED BY CONTRACTOR)

Use this once real calendar/free-time logic is implemented, and for current scaffold just to note launch behavior.

Example format:

```text
[DATE] [DEVICE MODEL] [ANDROID VERSION]

Scenario: Basic launch
Result: (e.g., app launches, placeholder UI visible, no crashes.)

Scenario: Calendar/free-time logic (once implemented)
Result: (describe behavior; see TODOs and ROADMAP for expectations.)

Issues / Bugs:
- (List any issues with clear repro steps.)
```

- [ ] TODO: No manual findings recorded yet.

---

## 6. After Running Tests – What to Update

After your runs, please update:

1. `STARTUP_TRUTH_REPORT.md`
   - Mark build/runtime as VERIFIED if applicable.
   - Note any known issues.
2. `VERSION_RELEASE_NOTES.md`
   - Add a new section if you change code.
3. `TODO.md` & `ROADMAP.md`
   - Check off items you complete.
   - Add new TODOs for bugs or improvements.
4. This file
   - Fill Build & Test results.
   - Fill Manual Test Findings.

---

## 7. Notes for Future AI / Maintainer

- Do not treat calendar and free-time logic as implemented until it really is; keep status labels honest.
- When you add calendar ingestion and interval-merging logic, extend this test plan with concrete scenarios (e.g., specific event sets → expected free-time blocks).
- If you add a real widget implementation, add widget-specific test steps here as well.
