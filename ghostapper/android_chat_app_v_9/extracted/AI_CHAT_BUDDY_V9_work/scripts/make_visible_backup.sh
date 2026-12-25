#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs/terminal" "$ROOT/ops_state"
exec > >(tee -a "$ROOT/logs/terminal/$(basename "$0").log") 2>&1
cd "$ROOT"
tar --exclude=.git --exclude=backend/.venv -czf "AI_CHAT_BUDDY_visible_backup_$(date +%Y%m%d_%H%M%S).tgz" .
