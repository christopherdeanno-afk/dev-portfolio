# Runtime Shell

Status: **PARTIALLY ACTIVE THROUGH PASS 10**

The runtime-shell architecture now has two explicit hosts around one canonical React GUI:

- `react_frontend/` — canonical host-independent GUI source and `FoundryDesktopAPI` contract;
- `development_host/` — verified loopback-only constrained-workspace test host using the existing Python dispatcher;
- `tauri_native_shell/` — intended production native host and Tauri adapter source, still uncompiled in this environment.

The lightweight host exists to let development/test work exercise real GUI→engine workflows here. It does not replace or prove the native Tauri host. Keep host-specific filesystem/native behavior behind `FoundryDesktopAPI`.
