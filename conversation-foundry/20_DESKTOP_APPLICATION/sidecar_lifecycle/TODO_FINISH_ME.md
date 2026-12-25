# TODO — Sidecar Lifecycle

FINISH_ME_STATUS: INCOMPLETE

Current boundary: Python sidecar supports multiple requests and clean EOF shutdown; native Tauri process supervision remains uncompiled.

- [x] Python process remains alive across multiple requests
- [x] EOF shutdown behavior verified
- [ ] spawn/health/failure/termination supervision in Tauri
- [ ] ensure no orphan sidecar after GUI exit/crash
- [ ] verify platform-specific packaged lifecycle
