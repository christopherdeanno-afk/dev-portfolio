#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs/terminal" "$ROOT/ops_state"
exec > >(tee -a "$ROOT/logs/terminal/$(basename "$0").log") 2>&1
cd "$ROOT"
tar -czf "logs/deployments/collected_logs_$(date +%Y%m%d_%H%M%S).tgz" ops_state logs
