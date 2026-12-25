# Desktop Application

Status: **PARTIALLY ACTIVE THROUGH PASS 10 — SHARED GUI + PYTHON DEVELOPMENT HOST VERIFIED; NATIVE TAURI UNCOMPILED**

Pass 08 established the intended React + Tauri 2 + frozen Python sidecar boundary and verified the Python desktop IPC endpoint/lifecycle. Pass 10 establishes one canonical host-agnostic React GUI plus a lightweight loopback development/test host that exercises the existing Python engine without requiring a Rust/Tauri build.

Production remains Tauri. The development host is private test infrastructure and must not be described as the shipped desktop runtime. Rust `call_engine` supervisor source is present, but Tauri/Rust compilation and native platform behavior, actual sidecar supervision, installer/package behavior, and customer distribution remain unverified until tested on an equipped native host.
