#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_load_runpod_env.sh"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs/terminal" "$ROOT/ops_state"
exec > >(tee -a "$ROOT/logs/terminal/$(basename "$0").log") 2>&1
cd "$ROOT"
python3 -m venv backend/.venv || true
source backend/.venv/bin/activate
pip install -r backend/requirements.txt
echo "RunPod bootstrap completed" >> ops_state/LAST_ACTION_LOG.md
