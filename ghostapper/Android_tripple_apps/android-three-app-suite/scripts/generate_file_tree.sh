#!/usr/bin/env bash
set -Eeuo pipefail
# Generate FILE_TREE.txt at the root and per-app level.
# Status: ACTIVE, STUB_ONLY, NOT_VERIFIED.

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# Root file tree
find . -maxdepth 10 -print | sort > FILE_TREE.txt

echo "Generated root FILE_TREE.txt"

declare -a APP_DIRS=(
  "apps/free-time-calendar-widget"
  "apps/local-first-habit-tracker"
  "apps/silent-communicator-text-board"
)

for app in "${APP_DIRS[@]}"; do
  if [ -d "$app" ]; then
    (cd "$app" && find . -maxdepth 10 -print | sort > FILE_TREE.txt)
    echo "Generated $app/FILE_TREE.txt"
  else
    echo "WARNING: App directory $app does not exist yet" >&2
  fi
done
