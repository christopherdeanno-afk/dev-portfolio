#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "Cleaning generated Python/pytest/runtime artifacts from release tree..."
find . -type d -name '__pycache__' -prune -exec rm -rf {} +
find . -type d -name '.pytest_cache' -prune -exec rm -rf {} +
find . -type f -name '*.pyc' -delete
rm -f ./ai_chat_buddy.db ./backend/ai_chat_buddy.db
rm -rf ./logs
rm -rf ./backend/.venv ./android/.gradle ./android/build ./android/app/build
rm -f ./android/local.properties

echo "Done. Rebuild FILE_TREE.txt after this if packaging a release."
