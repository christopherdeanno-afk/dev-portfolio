#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
mkdir -p runpod_env local_secrets config
if [[ ! -f runpod_env/backend.env ]]; then
  cp runpod_env/backend.env.example runpod_env/backend.env
  echo "Created runpod_env/backend.env from example. Edit it with real OPENAI_API_KEY/JWT_SECRET/backend URL."
else
  echo "runpod_env/backend.env already exists; not overwriting."
fi
if [[ ! -f config/ad_config.json ]]; then
  cp config/ad_config.owner_drop_in.example.json config/ad_config.json
  echo "Created config/ad_config.json from owner example. Edit Kindle/book promo links when ready."
else
  echo "config/ad_config.json already exists; not overwriting."
fi
echo "Done. Do not commit real env or secret config."
