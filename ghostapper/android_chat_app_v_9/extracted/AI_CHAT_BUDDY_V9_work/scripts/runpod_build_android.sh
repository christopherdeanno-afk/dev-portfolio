#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_load_runpod_env.sh"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs/terminal" "$ROOT/ops_state"
exec > >(tee -a "$ROOT/logs/terminal/$(basename "$0").log") 2>&1
cd "$ROOT"
if [ ! -x android/gradlew ]; then echo "FAILED_SELF_TEST: android/gradlew missing. Install/copy Gradle wrapper or run with system gradle." | tee -a ops_state/BUILD_STATE.md; exit 2; fi
cd android
./gradlew assembleDebug | tee ../logs/android_build/assembleDebug.log
