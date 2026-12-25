#!/bin/bash
# Launcher: starts the Inkwell server if it isn't running, then opens the UI.
cd "$(dirname "$(readlink -f "$0")")"
# Ensure Node >= 22.14 is on PATH (e.g. `nvm use` first, or export PATH here).
if ! curl -s -m 2 http://127.0.0.1:4747/api/health >/dev/null 2>&1; then
  setsid node --import tsx apps/server/src/main.ts >/tmp/inkwell.log 2>&1 < /dev/null &
  for i in $(seq 1 20); do
    curl -s -m 2 http://127.0.0.1:4747/api/health >/dev/null 2>&1 && break
    sleep 1
  done
fi
xdg-open http://127.0.0.1:4747 >/dev/null 2>&1 &
