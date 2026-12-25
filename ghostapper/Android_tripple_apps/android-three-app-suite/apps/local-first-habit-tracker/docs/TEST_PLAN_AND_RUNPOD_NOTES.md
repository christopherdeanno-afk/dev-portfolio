# TEST PLAN & RUNPOD NOTES – Local-First Habit Tracker

Status: **ACTIVE**, document **WORKING**. App scaffold and Room schema are **WORKING** in theory, but builds/runtime are **NOT_VERIFIED** in this environment.

This file tells a contractor (or RunPod/Docker environment) what to run, what to look for, and where to record results for **this app only**.

---

## 1. Environments

### 1.1 Local Android Studio

Recommended for interactive testing on a device/emulator.

- Android Studio Giraffe/Hedgehog or newer.
- Android SDK with API 34.
- JDK 17.

You may either:

- Open the entire `android-three-app-suite/` folder as a multi-app Gradle project, or
- Open **this folder** (`apps/local-first-habit-tracker`, containing `settings.gradle.kts`) as a **standalone** Gradle project root (recommended if you only care about this app).

### 1.2 RunPod / Docker (CLI-focused)

Use a container or RunPod image that has at least:

- Linux (Ubuntu or similar).
- JDK 17.
- Gradle 8.2+ (if no wrapper yet).
- Android SDK + build tools that can satisfy this project’s AGP and compileSdk settings.

Mount or copy the `local-first-habit-tracker/` folder into the container, e.g. (template only):

```bash
# Example (generic) – adjust image and paths for your setup

docker run --rm -it \
  -v /workspace/local-first-habit-tracker:/workspace/local-first-habit-tracker \
  -w /workspace/local-first-habit-tracker \
  your-android-image:latest \
  bash
```

Inside the container, follow the CLI commands below.

---

## 2. Commands to Run (This App Only)

From the **app root folder** `apps/local-first-habit-tracker/` (or the mounted equivalent):

```bash
# If/when Gradle wrapper exists:
./gradlew assembleDebug
./gradlew test

# If using system Gradle and no wrapper yet:
gradle assembleDebug
gradle test

# Or use helper scripts:
scripts/build_debug.sh
scripts/run_tests.sh
```

Record whether each command succeeds or fails and any errors.

Where to record:

- Section 4 (*Build & Unit Test Results*) of this file.
- Update `STARTUP_TRUTH_REPORT.md` with what is now VERIFIED.

---

## 3. Manual Device / Emulator Test Plan (Current Scaffold)

At this scaffold stage there is a **minimal but real habit list UI** (list/add/archive flows), but no completions/streaks/export yet.

### 3.1 Basic Launch Test

1. Install the debug APK built from this project.
2. Launch **Local-First Habit Tracker** on a device/emulator.
3. Verify:
   - App launches without crashing.
   - You see the home view with a "Habits" title, an input for a new habit name, and an "Add habit" button.
   - Tapping the button at the bottom toggles between home and settings stub text.

### 3.2 Habit List Add/Archive Behavior

1. On the home view, add two habits (e.g., `Read book` and `Exercise`).
2. Verify that both now appear in the list below.
3. Tap **Archive** on one of them.
4. Verify that the archived habit disappears from the active list.
5. Close and relaunch the app (once builds are VERIFIED) to ensure habits persist and archives are respected.

### 3.3 Baseline Storage Sanity (Future Extensions)

Once more advanced flows (completions, export/import) are implemented, extend this section to cover:

- Marking completions for specific days.
- Exporting data to JSON and re-importing it.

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

Use this once real habit flows are implemented, and for now just to note launch behavior.

Example format:

```text
[DATE] [DEVICE MODEL] [ANDROID VERSION]

Scenario: Basic launch
Result: (e.g., app launches, placeholder UI visible, no crashes.)

Scenario: Habit list and CRUD flows (once implemented)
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

- Do not treat habit list/CRUD, completion tracking, or backup/export as implemented until they really are; keep status labels honest.
- When you add real habit flows and backup/export logic, extend this test plan with concrete scenarios (e.g., specific sequences of habit creation/archiving → expected database state).
- Mirror the style used in the other apps’ TEST_PLAN docs so the suite stays consistent.
