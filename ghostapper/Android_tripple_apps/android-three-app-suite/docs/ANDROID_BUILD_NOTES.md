# Android Build Notes

Status: **ACTIVE**, instructions **WORKING**, build success **NOT_VERIFIED** here.


## Required Local SDK Configuration on Linux / Pop!_OS

Android Gradle tasks require a machine-local `local.properties` file containing `sdk.dir=...`. This file is intentionally ignored because the path is different on every machine.

From the repo root, run:

```bash
scripts/setup_android_sdk_local_properties.sh
```

The script searches `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `$HOME/Android/Sdk`, and common Linux SDK paths such as `/usr/lib/android-sdk`. It fails loudly if API 34 is not installed, because these modules currently use `compileSdk = 34`.

After it succeeds, run:

```bash
./gradlew clean build --no-daemon
```

For the full handoff report bundle, run:

```bash
scripts/collect_popos_reports.sh
```

## Recommended Tooling

- Android Studio (Giraffe / Hedgehog or newer).
- Android SDK with API 34 installed.
- Kotlin plugin compatible with Kotlin ~1.9.x.

## Steps to Build

1. Open Android Studio.
2. `File → Open...` and select `android-three-app-suite`.
3. Wait for Gradle sync to complete.
4. Choose a run configuration for one of the app modules.
5. Click **Run**.

## Using Gradle Wrapper

If a wrapper is not yet present:

1. Ensure system Gradle (8.2+) is installed.
2. From `android-three-app-suite/`, run:

   ```bash
   gradle wrapper
   ```

3. Re-open or refresh the project in Android Studio.
4. Use `./gradlew` for builds:

   ```bash
   ./gradlew :apps:free-time-calendar-widget:assembleDebug
   ```

## Notes

- If you change AGP or Kotlin versions, keep them in sync across modules.
- Update `STARTUP_TRUTH_REPORT.md` with any build problems and fixes.

## Simple Per-App Gradle Wrapper Flow (What We Actually Did)

This suite is designed so **each app folder under `apps/` can be its own Gradle project**. The pattern we use is:

1. Install a system Gradle once (e.g. via SDKMAN) so `gradle -v` works for your user.
2. For each app you care about, create a **local Gradle wrapper** inside that app folder.
3. After that, use that app’s `./gradlew` (or its `scripts/*.sh`) and ignore the global Gradle most of the time.

Example – Silent Communicator Text Board:

```bash
cd apps/silent-communicator-text-board

# one-time setup for THIS app only
gradle wrapper --gradle-version 8.4

# then use the local wrapper
./gradlew assembleDebug
./gradlew test

# or use the helper scripts in this folder
scripts/build_debug.sh
scripts/run_tests.sh
```

Same pattern for the other apps (paths change only in the `cd`):

- `apps/free-time-calendar-widget`
- `apps/local-first-habit-tracker`

Future AIs should follow this pattern instead of inventing new Gradle workflows.


## 2026-05-04C Build Compatibility Note

The Pop!_OS API 34 report moved the project past SDK discovery. Current build hardening changes:

- Local-First Habit Tracker now uses KSP for Room compiler generation instead of KAPT.
- This avoids the KAPT/Javac module access failure observed on OpenJDK 21.
- Silent Communicator's autosizing text code now imports Compose `Constraints` from `androidx.compose.ui.unit`.

Recommended developer validation sequence:

```bash
scripts/setup_android_sdk_local_properties.sh
scripts/collect_popos_reports.sh
```

Expected environment caveat:

- `connectedAndroidTest` requires an attached emulator/device.
- A failure there is not a source issue when `adb devices` is empty.
