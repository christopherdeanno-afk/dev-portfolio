# Handoff

## Current checkpoint

Pass 09.5 — **Targeted Navigation Regression Fix**. Product behavior remains at the verified Pass 08 boundary; Pass 09.5 changes private regression tooling only and adds no customer feature.

Cold-start order:

1. `RUSSIAN_DOLL_READ_ME.md`
2. root `START_HERE.md`
3. `DOCUMENTATION_DISCIPLINE.md`
4. `PROJECT_TRUTH.md`
5. `CURRENT_STATUS.md`
6. `SYSTEM_BOUNDARIES.md`
7. `RELEASE_GATE.md`
8. `36_EVIDENCE_AND_AUDIT/PASS_09_5_NAVIGATION_REGRESSION_EVIDENCE.md`
9. local Russian Doll docs for the branch being changed

## Current verified product boundary

Retain all Pass 01-08 claims/non-claims exactly as recorded. The newest product architecture work is the Pass 08 Python desktop-sidecar foundation plus uncompiled Tauri/React source scaffold.

## Documentation standing rule

A pass is not finished after code/tests alone. Update local owning docs, evidence/handoff, ancestor summaries, machine control/truth records, run `tools/documentation_audit.py`, then refresh/verify Russian Doll. Planned scaffold may remain compact; activated behavior must not remain documented as planned-only.

## Strong next product target

Either:

- canonical ownership portability for universal asset bytes/relationships; or
- private structural investigation of the richer ChatGPT dump containing real image/audio/media payloads, if supplied first.

Desktop compilation/packaging can proceed when a Rust/Cargo/npm-equipped host is available.

## Deferred

`tools/test_navigation_integrity.py` is no longer deferred for this targeted patch. Default/`--full` is the complete regression; `--fast` is preflight only and must never be reported as the full regression.

## Pass 09 regression closure

The retained Pass 08 product/development suite remains green at **33 test files / 104 tests / 0 failures / 0 timeouts** after documentation hardening. Read `36_EVIDENCE_AND_AUDIT/PASS_09_CLOSURE_STATUS.md` for exact final navigation/documentation closure state.

## Pass 09.5 regression handoff

Use `python3 tools/test_navigation_integrity.py --full` (or no mode flag) for complete relocation/tamper evidence. Expect numbered progress, heartbeats during long V4 subprocesses, and a final phase-timing table. Preserve the one-copy/full-verifier contract when changing this harness. Do not optimize by reducing depth, branch coverage, managed folders, relocation, tamper checks, or failure severity.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.

## Pass 10 continuation

The canonical GUI now belongs to `20_DESKTOP_APPLICATION/runtime_shell/react_frontend`; do not recreate a second GUI under Tauri. Use `development_host` for constrained GUI/engine iteration and `tauri_native_shell` for production-native integration. The Rust long-lived `call_engine` supervisor source is now present in the existing Tauri home. Next native work must compile/exercise that exact source, preserve the shared GUI contract, and obtain real Rust/Tauri host evidence before upgrading native claims.
