#!/usr/bin/env bash
set -Eeuo pipefail
# Run unit tests for all modules.
# Status: ACTIVE, NOT_VERIFIED.

set -euo pipefail

GRADLE_CMD="./gradlew"
if ! command -v "$GRADLE_CMD" &>/dev/null; then
  if command -v gradle &>/dev/null; then
    GRADLE_CMD="gradle"
  else
    echo "ERROR: Neither ./gradlew nor gradle found. Install Gradle or generate wrapper first." >&2
    exit 1
  fi
fi

"$GRADLE_CMD" test
