#!/usr/bin/env bash
set -Eeuo pipefail
# Build Silent Communicator Text Board debug APK.

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

GRADLE_CMD=""
if [ -x "./gradlew" ]; then
  GRADLE_CMD="./gradlew"
elif command -v gradle &>/dev/null; then
  GRADLE_CMD="gradle"
else
  echo "ERROR: Neither ./gradlew nor gradle found." >&2
  exit 1
fi

"$GRADLE_CMD" assembleDebug
