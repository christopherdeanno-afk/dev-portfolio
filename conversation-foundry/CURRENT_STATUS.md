# Current Status

Current phase: **Pass 09.5 targeted navigation-regression fix; Pass 08 product/desktop capabilities retained; release blocked**

Pass 09 is a private-development continuity pass. It intentionally adds no customer feature. Its job is to make the existing Pass 01-08 state recoverable without relying on chat history and to prevent future documentation drift.

Product behavior retained from Pass 08 includes the verified conversation pipeline, stable identity/organization, canonical ownership round trip, recovery backup/restore, one narrow old-real-ChatGPT-export compatibility profile, Foundry Vault/universal local assets/common-file extraction/search, and the verified Python desktop-sidecar boundary.

Pass 08 desktop truth remains bounded: React + Tauri 2 + frozen Python sidecar is the accepted production direction; Python desktop IPC/lifecycle is tested; Tauri/React source/config exists; Rust/Cargo compilation, npm frontend build, frozen sidecar bundle, installer, signing, and packaged platform behavior remain unverified.

Pass 09 documentation hardening adds/repairs:

- authoritative `DOCUMENTATION_DISCIPLINE.md`;
- a real `CLI_VERSION.md` matching references that previously pointed to a missing file;
- a machine-checkable `tools/documentation_audit.py`;
- a standing documentation-duty block in every generated `START_HERE.md` after refresh;
- current Pass 09 machine-readable control state instead of stale Pass 6/7 records;
- corrected local docs for activated project-control, desktop, platform, packaging, tooling, documentation, and evidence areas;
- operational new-pass/closure/documentation checklists.

`tools/test_navigation_integrity.py` was explicitly re-enabled for Pass 09.5 targeted work. Its redesigned full mode has completed successfully on the complete managed workspace; fast mode remains clearly non-equivalent preflight only.


## Pass 09 closure evidence

- Retained product/development regression: **33 files / 104 tests / PASS** with 0 failed or timed-out files.
- Documentation audit: **1,549 managed folders / 0 issues / 0 warnings / PASS**.
- Russian Doll final active-workspace closure: **1,549 managed / 1,549 discovered / 0 unmanaged / 0 missing docs / 0 propagation mismatches / 0 navigation-contract issues / depth 10 / PASS**.
- `tools/test_navigation_integrity.py`: **DEFERRED BY USER / NOT RUN**.
- These closure results do not broaden Pass 08 product capability claims or clear release gates.

## Pass 09.5 private-tooling status

The navigation-regression harness now exposes progress/timings and reuses one relocated baseline rather than repeating whole-workspace repair cycles after each generated-file mutation. Russian Doll V4 behavior/configuration contract remains complete and unmodified. This is private development-tooling work and does not broaden product capability or release claims.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.

## Pass 10 closure evidence

Pass 10 shared-GUI development-host implementation is green in the active workspace at 109/109 retained tests plus full navigation regression PASS. Native Tauri remains uncompiled/unverified and release remains blocked.
