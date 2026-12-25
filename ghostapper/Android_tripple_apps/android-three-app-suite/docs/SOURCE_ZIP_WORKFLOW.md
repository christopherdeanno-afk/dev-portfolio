# Source-Only Zip Workflow

Status: **WORKING** (doc), implementation **PARTIALLY_IMPLEMENTED** via scripts.

## Goal

Ensure the entire project can be:

- Zipped as **source-only**.
- Passed between humans and AIs.
- Opened without needing external services (beyond Android tooling).

## Include in the Zip

- All `apps/` modules (source, manifests, Gradle files, resources).
- Root and per-app docs (`README.md`, `ROADMAP.md`, `TODO.md`, truth reports, handoff guides).
- `config/*.example` files (no real secrets).
- `scripts/` helper scripts.
- `shared/` modules if/when added.
- `tests/` and source test files.

## Exclude from the Zip

- `build/` directories.
- `.gradle/`, `.idea/`, `local.properties`, `*.iml`.
- `.env` and any non-example config files.
- API keys, keystores, or secrets.
- Generated APK/AABs, large logs, or dumps.

## Example Command

From the directory containing `android-three-app-suite/`:

```bash
zip -r android-three-app-suite-src.zip android-three-app-suite \
  -x "**/build/*" "**/.gradle/*" "**/.idea/*" "**/local.properties" "*.iml" "*.apk" "*.aab" "**/.env" "**/.env.*"
```

## Verification Script

- `scripts/verify_source_zip_contents.sh` provides a basic sanity check.
- Status: **STUB_ONLY** – contractor should improve checks over time.

Always update `STARTUP_TRUTH_REPORT.md` if you change what is included or excluded.
