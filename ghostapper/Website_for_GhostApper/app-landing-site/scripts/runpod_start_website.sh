#!/usr/bin/env sh
set -eu

echo "Starting App Landing Site on RunPod..."
echo "Default container port: 8080"
echo "If running without Docker, use: npm install && npm run dev -- --host 0.0.0.0"

if command -v docker >/dev/null 2>&1; then
  docker compose up --build -d
  echo "Docker compose started. Check /healthz on the exposed RunPod HTTP port."
else
  echo "Docker not found. Using Node fallback with Astro preview on port 8080."
  npm ci
  npm run build
  npm run preview -- --host 0.0.0.0 --port 8080
fi
