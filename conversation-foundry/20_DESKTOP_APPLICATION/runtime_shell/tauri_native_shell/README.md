# Tauri Native Shell

Status: **PRODUCTION HOST SOURCE IMPLEMENTED THROUGH PASS 10 — NATIVE BUILD UNVERIFIED HERE**

Tauri remains the intended production desktop host. Pass 10 removes duplicate GUI ownership from this directory: `src/App.tsx` consumes the canonical application from sibling `react_frontend`, while `src/desktopBridge.ts` implements the Tauri-specific `FoundryDesktopAPI` adapter.

Pass 10 also implements the Rust-side long-lived `call_engine` sidecar-supervisor source in `src-tauri/src/lib.rs`: it resolves/spawns the configured bundled sidecar, writes bounded protocol-v1 JSON-lines requests to stdin, routes stdout responses by request ID, propagates protocol/process errors, restarts a dead child on the next request, and kills the held child when supervisor state is dropped.

Rust/Cargo are unavailable in the current execution environment. Therefore this source is **present and statically contract-tested, not compiled or natively executed here**. The user/native integration host must compile and exercise it before any native PASS claim.

Do not copy/fork the canonical GUI back into this folder.
