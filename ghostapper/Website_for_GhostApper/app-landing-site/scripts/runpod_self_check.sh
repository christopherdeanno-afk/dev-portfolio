#!/usr/bin/env sh
set -eu

URL="${1:-http://localhost:8080/healthz}"
echo "Checking website health at $URL"

if command -v curl >/dev/null 2>&1; then
  if curl -fsS "$URL"; then
    echo
    echo "OK: website health check passed."
  else
    echo
    echo "FAILED: website health check did not pass."
    echo "Start the app first with: scripts/runpod_start_website.sh"
    exit 1
  fi
else
  echo "WARN: curl not installed. Manually open $URL"
fi
