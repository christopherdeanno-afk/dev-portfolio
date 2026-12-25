# CHANGELOG

## 2026-08-09 — Pass 09.5

- Optimized and instrumented `test_navigation_integrity.py` without changing `russian_doll.py`.
- Added default full / explicit `--full` and clearly bounded `--fast` modes.
- Added numbered progress, heartbeats, phase timings, and total timing.
- Removed repeated per-generated-file refresh/verify repair cycles while retaining one complete combined tamper verify, one repair refresh, and one final complete verify.

## 2026-08-09 — Pass 09

- Initialized/upgraded by Russian Doll system and added documentation-hardening tooling.
