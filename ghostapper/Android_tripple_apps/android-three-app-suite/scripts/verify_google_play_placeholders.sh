#!/usr/bin/env bash
set -Eeuo pipefail

echo "Scanning for Google Play compliance placeholders..."
hits="$(grep -RIn --exclude-dir=.git --exclude-dir=build --exclude='*.zip' 'PLACEHOLDER_ONLY\|REPLACE_WITH\|example.com' . || true)"

if [[ -n "${hits}" ]]; then
  echo "ERROR: Google Play compliance placeholders are still present."
  echo "These are acceptable during development but MUST be replaced before Play Console submission."
  echo
  echo "${hits}"
  exit 42
fi

echo "No Google Play placeholder markers found."
