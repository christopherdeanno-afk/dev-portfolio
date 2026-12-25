#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${AI_CHAT_BUDDY_ENV_FILE:-$REPO_ROOT/runpod_env/backend.env}"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "$ENV_FILE"
  set +a
  echo "[env] loaded $ENV_FILE"
else
  echo "[env] NOT_CONFIGURED: $ENV_FILE not found. Copy runpod_env/backend.env.example to runpod_env/backend.env"
fi
