# Android Three-App Suite – Audit and Upgrade Report V2

Status: **PATCHED_STATIC_AUDIT_ONLY**

I inspected the uploaded source-only zip and made one practical upgrade pass focused on the things most likely to block a developer from opening/building the project.

## What this project is

This is a three-app Android suite scaffold:

1. **Free Time Calendar Widget** – currently has a Compose screen and a working JVM-tested interval/free-time calculator, but real calendar provider access and the actual home-screen widget are still not implemented.
2. **Local-First Habit Tracker** – currently has a Compose UI and a Room-backed add/archive/list flow scaffold.
3. **Silent Communicator Text Board** – currently has a Compose input/display flow, max-brightness/orientation behavior, local SharedPreferences phrase history, and JVM tests for history logic.

## My honest read

This is not launch-ready yet, but it is a useful real scaffold. The best first launch candidate is still **Silent Communicator Text Board**, because it has no sensitive permissions, no backend, no account system, and the simplest Play Store compliance story.

The habit tracker is second-best. The calendar widget is the riskiest because real calendar permission and widget behavior require more Android-specific work and Play policy care.

## Things I fixed in this pass

- Removed a likely Gradle repository conflict from the root `build.gradle.kts`.
- Added missing `proguard-rules.pro` files referenced by the app build files.
- Added simple vector `app_icon.xml` resources for all three apps.
- Updated manifests to use those drawable icons instead of missing `@mipmap/ic_launcher` files.
- Changed XML theme parents away from `Theme.Material3.DayNight.NoActionBar`, which can fail without the Material Components XML dependency. Compose still supplies the Material3 UI theme in Kotlin.
- Added missing Material3 `TopAppBar` experimental opt-in annotations.
- Fixed missing Kotlin imports in the habit tracker.
- Changed the Silent Communicator display-mode side effect so brightness/orientation changes are triggered through `LaunchedEffect` instead of being called directly during normal composition.
- Copied the existing Gradle wrapper files into the root project and the two app folders that did not have wrappers, so `./gradlew` is available more consistently.
- Rebuilt `FILE_TREE.txt` files.

## What I could not verify here

This container does not have a full Android SDK/Gradle build environment configured, so I could not run Android Studio, assemble APKs, or run Android/Gradle tests here.

The next person should still run:

```bash
./gradlew :apps:free-time-calendar-widget:assembleDebug
./gradlew :apps:local-first-habit-tracker:assembleDebug
./gradlew :apps:silent-communicator-text-board:assembleDebug
./gradlew test
```

If opening one app standalone:

```bash
cd apps/silent-communicator-text-board
./gradlew assembleDebug
./gradlew test
```

## Main remaining launch blockers

### Suite-wide

- Package names are still `com.example...` and must be replaced before Play Store launch.
- App names/icons are temporary and need real branding.
- No real signing config is set up.
- No privacy policy URL/support URL is configured.
- Ads and Billing are documentation/config stubs only.
- No Play Store screenshots, descriptions, or store listing assets exist.

### Free Time Calendar Widget

- Real CalendarContract query is not implemented.
- Runtime permission request flow is not implemented.
- Actual home-screen widget provider/layout/glance implementation is not implemented.
- Calendar permission adds Play Store review risk.

### Local-First Habit Tracker

- Basic Room flow exists, but no habit completion/check-in model exists yet.
- No streak/calendar/analytics/reminder functionality exists yet.
- Settings/export/privacy controls are still mostly stub text.

### Silent Communicator Text Board

- This is the closest to a usable MVP.
- Needs real-device testing for brightness/orientation behavior.
- Needs better display UI controls before launch if desired.
- Needs final icon/app name/privacy/support page.

## Recommended next move

Do not try to launch all three at once.

Recommended order:

1. Finish and test **Silent Communicator Text Board** first.
2. Then improve **Local-First Habit Tracker**.
3. Treat **Free Time Calendar Widget** as a later, higher-risk app because of calendar permission and widget complexity.
