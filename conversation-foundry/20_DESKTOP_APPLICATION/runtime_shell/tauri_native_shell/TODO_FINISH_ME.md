# TODO — Tauri Native Shell

Pass 10 completed:
- [x] consume the canonical sibling React application;
- [x] implement the Tauri-side `FoundryDesktopAPI` TypeScript adapter source;
- [x] implement Rust long-lived `call_engine` sidecar-supervisor source;
- [x] add static tests for sidecar spawn/write/stdout routing registration and explicit native-build non-claim;
- [x] keep native dialog/drop/opener responsibilities outside the canonical GUI.

Still required on a Rust/Tauri-equipped host:
- [ ] compile the Rust supervisor and fix any target/toolchain-specific issues found by Cargo;
- [ ] prove bundled Python sidecar launch, multiple request/response lifecycle, crash/restart behavior, and app-shutdown termination;
- [ ] install/lock/build frontend dependencies;
- [ ] run real native open/save/folder/drag-drop/reveal/open-default tests;
- [ ] build and test platform packages/installers.

Until those items have evidence, describe the bridge as **source implemented / native build unverified**, not as a verified native desktop runtime.
