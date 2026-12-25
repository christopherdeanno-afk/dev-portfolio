# Evidence Log — Desktop Application

## Pass 08

Verified Python desktop IPC/sidecar lifecycle and selected-path -> existing Vault asset ingest/search path. Tauri/React source/config/native-file contracts exist but were not compiled/built.

See `../36_EVIDENCE_AND_AUDIT/PASS_08_DESKTOP_INTEGRATION_FOUNDATION_EVIDENCE.md`.

## Pass 10 — dual GUI host foundation

Pass 10 checked the scaffold before adding capability. Existing `react_frontend`, `tauri_native_shell`, IPC, native-file-workflow, and desktop-test homes were reused. Only `runtime_shell/development_host` was added because no existing host-specific leaf represented the constrained-workspace runner.

Verified here: canonical TypeScript compile, loopback development host, allowlisted Python engine bridge, configured file/folder/save simulations, simulated drop events, record-only reveal/open-default, real Vault asset ingest/search through HTTP, and Tauri source consumption of the same canonical app.

Source implemented but not natively verified here: Rust `call_engine` supervisor. Still unverified: Tauri/Rust compilation, real native dialogs/drop/opener behavior, actual bundled-sidecar lifecycle, frozen sidecar packaging, installers, and platform release behavior.

## Pass 10 production supervisor source

The existing Tauri source home now contains a long-lived Rust `call_engine` supervisor implementation that uses the configured sidecar/protocol contract. Static source-contract tests pass here; Cargo/native execution remains a separate user-host validation gate.
