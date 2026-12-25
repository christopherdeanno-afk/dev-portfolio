# TEST PLAN & RUNPOD NOTES – Silent Communicator Text Board

Status: **ACTIVE**, document **WORKING**, actual device/RunPod validation **NOT_VERIFIED**.

This file tells a contractor (or your RunPod/Docker environment) exactly **what to run, what to look for, and what to save back into the repo** for future AI work.

---

## 1. Environments

### 1.1 Local Android Studio

Recommended for interactive testing on a device/emulator.

- Android Studio Giraffe/Hedgehog or newer.
- Android SDK with API 34.
- JDK 17.

You may either:

- Open the entire `android-three-app-suite/` folder as a multi-app Gradle project, or
- Open **this folder** (`apps/silent-communicator-text-board`, containing `settings.gradle.kts`) as a **standalone** Gradle project root (recommended if you only care about this app).

### 1.2 RunPod / Docker (CLI-focused)

Use a container or RunPod image that has at least:

- Linux (Ubuntu or similar).
- JDK 17.
- Gradle 8.2+ (if no wrapper yet).
- Android SDK + build tools that can satisfy this project’s AGP and compileSdk settings.

**Mount or copy** the `android-three-app-suite/` folder into the container, e.g.:

```bash
# Example (generic) – adjust image and paths for your setup
# This is a TEMPLATE, not a guaranteed working command.

docker run --rm -it \
  -v /workspace/android-three-app-suite:/workspace/android-three-app-suite \
  -w /workspace/android-three-app-suite \
  your-android-image:latest \
  bash
```

Inside the container, follow the CLI commands in the next section.

---

## 2. Commands to Run (Silent Communicator Only)

From **project root** `android-three-app-suite/`:

```bash
# If using Gradle wrapper (after it exists):
./gradlew :apps:silent-communicator-text-board:assembleDebug
./gradlew :apps:silent-communicator-text-board:test

# If using system Gradle and no wrapper yet:
gradle :apps:silent-communicator-text-board:assembleDebug
gradle :apps:silent-communicator-text-board:test
```

Alternatively, from the **app root folder** `apps/silent-communicator-text-board/` you can run:

```bash
scripts/build_debug.sh
scripts/run_tests.sh
```

These helper scripts prefer `./gradlew` in the app folder when available, and otherwise fall back to system `gradle`.

Record whether each command:

- Succeeds.
- Fails (with exact error message and stack traces).

**Where to record results:**

- Update this file under:
  - [ ] `Build & Unit Test Results` (section 4).
- Update app-level `STARTUP_TRUTH_REPORT.md` with what is now VERIFIED vs NOT_VERIFIED.

---

## 3. Manual Device / Emulator Test Plan

After `assembleDebug` succeeds, install and run the app on a physical device or emulator.

### 3.1 Basic Flow (Happy Path)

1. Launch **Silent Communicator Text Board**.
2. In the input screen:
   - Type `TAXI`.
   - Tap **Display**.
3. Verify:
   - Screen rotates (or is forced) to **landscape**.
   - Screen brightness appears to jump toward maximum.
   - Device does not sleep while the message is displayed.
   - `TAXI` is large, centered, and fully readable.
4. Tap anywhere.
5. Verify:
   - You return to the input screen.
   - Orientation and brightness return to normal.

### 3.2 Phrase History Behavior

1. On the input screen, type three distinct phrases in succession, using **Display** each time, e.g.:
   - `TAXI`
   - `NEED WATER`
   - `MEET AT GATE B12`
2. After returning from display mode, scroll to **Recent messages**.
3. Verify:
   - All three phrases appear.
   - They appear in **most-recent-first** order.
   - Tapping a phrase copies it back into the input TextField.
4. Tap **Clear history**.
5. Verify:
   - The list disappears.

### 3.3 Auto-Sizing Edge Cases

Test with at least these inputs:

- Very short:
  - `OK`
  - `HI`
- Medium:
  - `TAXI PLEASE`
  - `CAN WE TALK OUTSIDE?`
- Long:
  - A full sentence that might wrap across several lines.

For each, verify at least subjectively that:

- Text remains readable.
- No extreme clipping or microscopic text.

**Note:** Per current docs, the auto-sizing algorithm is **ACTIVE** but still **NOT_VERIFIED** on real devices. This section is exactly what should be used to move that toward VERIFIED.

---

## 4. Build & Unit Test Results (TO BE FILLED BY CONTRACTOR)

Use this as a running log. Do not delete previous entries; append.

Example format:

```text
[DATE] [ENVIRONMENT]
Command: ./gradlew :apps:silent-communicator-text-board:assembleDebug
Result: SUCCESS / FAILURE
Notes: (SDK versions, any warnings, etc.)

Command: ./gradlew :apps:silent-communicator-text-board:test
Result: SUCCESS / FAILURE
Notes: (which tests ran, any failures).
```

Append your runs here:

- [ ] TODO: No runs recorded yet.

---

## 5. Manual Test Findings (TO BE FILLED BY CONTRACTOR)

Capture any device/emulator findings here.

Suggested structure:

```text
[DATE] [DEVICE MODEL] [ANDROID VERSION]

Scenario: Basic flow (TAXI)
Result: (e.g., orientation OK, brightness OK, text legible, no crashes.)

Scenario: Phrase history (3 phrases, clear history)
Result: (e.g., all behaviors correct / any glitches.)

Scenario: Auto-sizing edge cases
Result: (e.g., long sentence wraps but remains readable; no clipping.)

Issues / Bugs:
- (List any issues with clear repro steps.)
```

- [ ] TODO: No manual findings recorded yet.

---

## 6. After Running Tests – What to Update

After your RunPod/Docker and device tests, please **update all of the following** so future AIs and contractors see the truth:

1. **App-level truth report**
   - File: `apps/silent-communicator-text-board/STARTUP_TRUTH_REPORT.md`
   - Update:
     - What is now **VERIFIED**.
     - Any parts that remain **NOT_VERIFIED** or **BLOCKED**.

2. **Version notes**
   - File: `apps/silent-communicator-text-board/VERSION_RELEASE_NOTES.md`
   - Add a new version section if you make code changes.
   - Summarize:
     - What you fixed or improved.
     - Which tests were run.

3. **TODO / ROADMAP**
   - Files:
     - `apps/silent-communicator-text-board/TODO.md`
     - `apps/silent-communicator-text-board/ROADMAP.md`
   - Mark any completed items as done.
   - Add new TODOs for observed issues or future improvements.

4. **This TEST_PLAN_AND_RUNPOD_NOTES.md file**
   - Check off the placeholder TODOs.
   - Append your log entries and findings.

The goal is that the next AI (or human) who unzips this project can read these docs and immediately see:

- What was run.
- What passed.
- What is still experimental or fragile.

---

## 7. Notes for Future AI / Maintainer

- Do not silently change behavior without updating:
  - `STARTUP_TRUTH_REPORT.md`
  - `VERSION_RELEASE_NOTES.md`
  - This file.
- If you add real billing or ads:
  - Update `docs/MONETIZATION_NOTES.md`.
  - Ensure no API keys or secret IDs leak into source.
- If you significantly change the auto-sizing algorithm:
  - Document the new approach here and in `docs/ARCHITECTURE.md`.
  - Add or update tests that describe the new expected behavior clearly.
