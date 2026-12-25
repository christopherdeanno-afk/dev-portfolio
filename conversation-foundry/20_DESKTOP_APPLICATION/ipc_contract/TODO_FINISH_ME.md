# TODO — Desktop IPC Contract

FINISH_ME_STATUS: INCOMPLETE

Current boundary: Python `conversation_foundry.desktop_ipc` v1 over bounded stdin/stdout JSON-lines is verified; Rust/Tauri supervision is not compiled.

- [x] versioned request/response envelope
- [x] explicit operation allowlist and malformed/unknown fail-closed behavior
- [x] multi-request sidecar lifecycle over one process
- [ ] implement/compile Rust supervisor bridge
- [ ] verify frontend-to-Tauri-to-sidecar end-to-end calls
- [ ] version/migrate protocol deliberately before incompatible changes
