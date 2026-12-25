#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs/terminal" "$ROOT/ops_state"
exec > >(tee -a "$ROOT/logs/terminal/$(basename "$0").log") 2>&1
cd "$ROOT"
echo "APPROVAL_REQUIRED: This script will not push unless APPROVED_GITHUB_PUSH=true"
git status --short
git diff --stat || true
if grep -R "sk-" . --exclude-dir=.git --exclude-dir=.venv; then echo "BLOCKED: possible secret found"; exit 3; fi
if [ "${APPROVED_GITHUB_PUSH:-false}" != "true" ]; then echo "Set APPROVED_GITHUB_PUSH=true to continue."; exit 4; fi
git add .
git commit -m "${COMMIT_MESSAGE:-AI Chat Buddy scaffold update}"
git push
