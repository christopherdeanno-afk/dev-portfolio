#!/usr/bin/env sh
set -eu

NAME="app-landing-site-release.zip"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python3 scripts/generate_file_tree.py

rm -f "$NAME"
zip -r "$NAME" . \
  -x "node_modules/*" \
  -x "dist/*" \
  -x ".astro/*" \
  -x ".git/*" \
  -x "*.zip"

echo "OK: wrote $NAME"
