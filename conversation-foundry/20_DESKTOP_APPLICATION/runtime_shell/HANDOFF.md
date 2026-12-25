# Runtime Shell Handoff

Current status: Pass 08 records React + Tauri 2 + frozen Python sidecar as intended architecture; Tauri/React shell remains source/config scaffold only.

Last verified evidence: `36_EVIDENCE_AND_AUDIT/PASS_08_DESKTOP_INTEGRATION_FOUNDATION_EVIDENCE.md`.

Known blockers/non-claims: root `PROJECT_TRUTH.md` and local TODO control breadth; no broader support is implied.

Documentation updated: Pass 09.

Next action: extend only with bounded evidence and update this local chain.

## Pass 10 — dual GUI host foundation

Pass 10 checked the scaffold before adding capability. Existing `react_frontend`, `tauri_native_shell`, IPC, native-file-workflow, and desktop-test homes were reused. Only `runtime_shell/development_host` was added because no existing host-specific leaf represented the constrained-workspace runner.

Verified here: canonical TypeScript compile, loopback development host, allowlisted Python engine bridge, configured file/folder/save simulations, simulated drop events, record-only reveal/open-default, real Vault asset ingest/search through HTTP, and Tauri source consumption of the same canonical app.

Source implemented but not natively verified here: Rust `call_engine` supervisor. Still unverified: Tauri/Rust compilation, real native dialogs/drop/opener behavior, actual bundled-sidecar lifecycle, frozen sidecar packaging, installers, and platform release behavior.
