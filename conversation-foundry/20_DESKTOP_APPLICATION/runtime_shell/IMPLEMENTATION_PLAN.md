# IMPLEMENTATION PLAN

1. FINISH ME
2. FINISH ME
3. FINISH ME

## Pass 10 — dual GUI host foundation

Pass 10 checked the scaffold before adding capability. Existing `react_frontend`, `tauri_native_shell`, IPC, native-file-workflow, and desktop-test homes were reused. Only `runtime_shell/development_host` was added because no existing host-specific leaf represented the constrained-workspace runner.

Verified here: canonical TypeScript compile, loopback development host, allowlisted Python engine bridge, configured file/folder/save simulations, simulated drop events, record-only reveal/open-default, real Vault asset ingest/search through HTTP, and Tauri source consumption of the same canonical app.

Source implemented but not natively verified here: Rust `call_engine` supervisor. Still unverified: Tauri/Rust compilation, real native dialogs/drop/opener behavior, actual bundled-sidecar lifecycle, frozen sidecar packaging, installers, and platform release behavior.
