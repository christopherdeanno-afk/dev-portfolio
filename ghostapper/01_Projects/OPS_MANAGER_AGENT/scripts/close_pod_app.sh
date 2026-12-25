#!/usr/bin/env bash
set -euo pipefail

LOCAL_PORT="${LOCAL_PORT:-8011}"

if command -v lsof >/dev/null 2>&1; then
  PIDS="$(lsof -tiTCP:${LOCAL_PORT} -sTCP:LISTEN || true)"
  if [[ -z "${PIDS}" ]]; then
    echo "No local listener found on port ${LOCAL_PORT}."
    exit 0
  fi
  echo "Stopping local listener(s) on port ${LOCAL_PORT}: ${PIDS}"
  kill ${PIDS} || true
  echo "Done."
  exit 0
fi

echo "lsof not found. Close the SSH tunnel process manually."
