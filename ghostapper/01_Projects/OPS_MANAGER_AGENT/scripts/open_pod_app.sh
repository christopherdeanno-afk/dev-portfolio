#!/usr/bin/env bash
set -euo pipefail

POD_HOST="${POD_HOST:-103.196.86.88}"
POD_PORT="${POD_PORT:-56394}"
POD_USER="${POD_USER:-root}"
POD_SSH_KEY="${POD_SSH_KEY:-$HOME/.ssh/id_ed25519}"
LOCAL_PORT="${LOCAL_PORT:-8011}"
REMOTE_PORT="${REMOTE_APP_PORT:-8011}"

if [[ ! -f "${POD_SSH_KEY}" ]]; then
  echo "Missing SSH key: ${POD_SSH_KEY}"
  exit 1
fi

if command -v lsof >/dev/null 2>&1; then
  if lsof -iTCP:"${LOCAL_PORT}" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Local port ${LOCAL_PORT} is already in use."
    echo "If the app already opens at http://127.0.0.1:${LOCAL_PORT}/login, use that."
    exit 0
  fi
fi

echo "Starting secure tunnel to pod..."
ssh -fN \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 \
  -i "${POD_SSH_KEY}" \
  -L "${LOCAL_PORT}:127.0.0.1:${REMOTE_PORT}" \
  -p "${POD_PORT}" \
  "${POD_USER}@${POD_HOST}"

sleep 1
if curl -sS "http://127.0.0.1:${LOCAL_PORT}/health" >/dev/null 2>&1; then
  echo "App is live: http://127.0.0.1:${LOCAL_PORT}/login"
else
  echo "Tunnel started, but health check did not respond yet."
  echo "Try opening: http://127.0.0.1:${LOCAL_PORT}/login"
fi

if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://127.0.0.1:${LOCAL_PORT}/login" >/dev/null 2>&1 || true
elif command -v open >/dev/null 2>&1; then
  open "http://127.0.0.1:${LOCAL_PORT}/login" >/dev/null 2>&1 || true
fi
