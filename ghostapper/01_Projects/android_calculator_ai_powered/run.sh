#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"

if [ ! -d ".venv" ]; then
  echo "Missing .venv. Run setup steps in README.md." >&2
  exit 1
fi

source .venv/bin/activate
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
