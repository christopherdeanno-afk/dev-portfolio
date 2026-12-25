#!/usr/bin/env sh
set -eu

echo "== Local self-check =="
node --version || true
npm --version || true
npm install
npm run self-check
npm run build
echo "OK: local self-check completed."
