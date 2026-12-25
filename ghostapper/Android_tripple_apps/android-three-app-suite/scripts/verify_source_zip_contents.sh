#!/usr/bin/env bash
set -Eeuo pipefail
# Basic verification for a source-only zip for this project.
# Status: STUB_ONLY, NOT_VERIFIED.

set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 path/to/android-three-app-suite-src.zip" >&2
  exit 1
fi

ZIP_PATH="$1"

if [ ! -f "$ZIP_PATH" ]; then
  echo "ERROR: Zip file not found: $ZIP_PATH" >&2
  exit 1
fi

# List contents and perform simple greps. For deeper checks, extend this script.

echo "Inspecting zip: $ZIP_PATH" >&2

unzip -l "$ZIP_PATH" | grep -E "build/|\.gradle/|\.idea/|local\.properties|\.env" && {
  echo "WARNING: Potentially excluded files detected above. Review manually." >&2
} || {
  echo "No obvious excluded paths detected in listing (not a guarantee)." >&2
}

exit 0
