# Startup Truth Report

Last updated: 2026-05-03

## Project status

Status: `RUNPOD_RUNTIME_VERIFIED_STATIC_WEBSITE`

This project now has real RunPod runtime proof captured in:
`diagnostics/`

## Current truth

- The site was executed in the RunPod pod runtime and served with Astro preview.
- Start command proven: `npm run preview -- --host 0.0.0.0`
- Internal port proven: `4321`
- Homepage and all 13 expected routes returned `HTTP/1.1 200 OK`.
- `npm ci`, `npm run scaffold-check`, `npm run check`, and `npm run build` all passed.

## RunPod proof files

- `diagnostics/RUNPOD_RUNTIME_PROOF.md`
- `diagnostics/TELEMETRY_SUMMARY.json`
- `diagnostics/runpod-environment-info.log`
- `diagnostics/runpod-install-build.log`
- `diagnostics/runpod-container-start.log`
- `diagnostics/runpod-port-mapping.log`
- `diagnostics/runpod-curl-homepage.log`
- `diagnostics/runpod-curl-routes.log`
- `diagnostics/runpod-process-list.log`
- `diagnostics/runpod-disk-memory.log`
- `diagnostics/docker-build.log`
- `diagnostics/docker-run.log`

## Not yet proven in this pod runtime

- Docker-based container verification is `NOT_TESTED` because Docker is not installed in this pod runtime.

## Known stub-only features

- email connector
- ads provider
- contact storage
- blog expansion
- admin dashboard
- account dashboard
- status service
- future domain email
