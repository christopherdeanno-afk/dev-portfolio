#!/usr/bin/env bash
set -Eeuo pipefail

# Fail-through report collector for Pop!_OS/Linux.
# Every Gradle failure is captured with an explicit exit code so the next AI/dev
# pass can fix real errors instead of guessing from terminal screenshots.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
mkdir -p reports

run_report() {
  local name="$1"
  shift
  {
    echo "===== RUNNING: $* ====="
    set +e
    "$@"
    local code=$?
    set -e
    echo
    echo "===== EXIT CODE: ${code} ====="
  } > "reports/${name}.txt" 2>&1
  return 0
}

{
  echo "PWD:"
  pwd
  echo
  echo "SYSTEM:"
  uname -a
  echo
  echo "JAVA:"
  java -version
  echo
  echo "GRADLE:"
  ./gradlew --version
  echo
  echo "ANDROID_HOME=${ANDROID_HOME:-}"
  echo "ANDROID_SDK_ROOT=${ANDROID_SDK_ROOT:-}"
  echo
  echo "LOCAL_PROPERTIES:"
  if [[ -f local.properties ]]; then
    cat local.properties
  else
    echo "local.properties is missing"
  fi
  echo
  echo "ADB:"
  adb version || true
  echo
  echo "DEVICES:"
  adb devices || true
  echo
  echo "SDK PLATFORMS:"
  sdk_dir=""
  if [[ -f local.properties ]]; then
    sdk_dir="$(sed -n 's/^sdk.dir=//p' local.properties | tail -n 1)"
  fi
  if [[ -n "$sdk_dir" && -d "$sdk_dir/platforms" ]]; then
    find "$sdk_dir/platforms" -maxdepth 1 -type d -name 'android-*' -printf '%f\n' | sort
  else
    echo "No sdk.dir/platforms directory available"
  fi
} > reports/environment.txt 2>&1

run_report sdk_local_properties scripts/setup_android_sdk_local_properties.sh
run_report gradle_tasks ./gradlew tasks --all --no-daemon
run_report clean_build ./gradlew clean build --no-daemon
run_report unit_tests ./gradlew test --no-daemon
run_report lint ./gradlew lint --no-daemon
run_report assemble_debug ./gradlew assembleDebug --no-daemon
run_report dependencies ./gradlew dependencies --no-daemon
run_report build_environment ./gradlew buildEnvironment --no-daemon
run_report connected_android_tests ./gradlew connectedAndroidTest --no-daemon

find . -path "*/build/outputs/apk/debug/*.apk" -type f -print > reports/debug_apks.txt 2>&1
find . -maxdepth 4 -type f | sort > reports/file_inventory_depth4.txt 2>&1
find . -type f | sort > reports/file_inventory_full.txt 2>&1

cat > reports/manual_smoke_test.md <<'EOF'
# Manual Smoke Test

Date:
Machine: Pop!_OS Linux
Android device/emulator:

## App 1: Free Time Calendar Widget

### Launch
- Result:
- Notes:

### Grant calendar permission
- Result:
- Notes:

### Shows real calendar-derived free blocks
- Result:
- Notes:

## App 2: Local-First Habit Tracker

### Launch
- Result:
- Notes:

### Create habit
- Result:
- Notes:

### Mark habit done today
- Result:
- Notes:

### Undo done today
- Result:
- Notes:

### Restart app and verify persistence
- Result:
- Notes:

## App 3: Silent Communicator Text Board

### Launch
- Result:
- Notes:

### Type phrase
- Result:
- Notes:

### Display phrase full-screen
- Result:
- Notes:

### Save/select/clear phrase history
- Result:
- Notes:

### Restart app and verify history behavior
- Result:
- Notes:
EOF

echo "Report collection complete. Zip the repo from its parent folder and send it back."
