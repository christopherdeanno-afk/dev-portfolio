# Final Handoff Guide

Last updated: 2026-05-03

This pass includes real RunPod runtime proof in `diagnostics/`.

## First files to read

1. `STARTUP_TRUTH_REPORT.md`
2. `BUILD_TRUTH_REPORT.md`
3. `diagnostics/RUNPOD_RUNTIME_PROOF.md`
4. `diagnostics/TELEMETRY_SUMMARY.json`

## Exact restart command on pod

```bash
cd /root/Website_for_GhostApper/app-landing-site && export NVM_DIR="$HOME/.nvm" && . "$NVM_DIR/nvm.sh" && nvm use 22 >/dev/null && npm run preview -- --host 0.0.0.0
```

## Exact next command to run

```bash
bash scripts/runpod_self_check.sh http://localhost:4321/
```

## What this proves

- `npm ci` PASS
- `npm run scaffold-check` PASS
- `npm run check` PASS
- `npm run build` PASS
- RunPod preview server PASS
- Homepage + all 13 expected routes PASS via `curl -I`

## Not proven in this runtime

- Docker build/run checks are `NOT_TESTED` because Docker is not installed in this pod runtime.

## What should not be rebuilt

Do not rebuild from scratch. Continue from this source tree and diagnostics evidence.
