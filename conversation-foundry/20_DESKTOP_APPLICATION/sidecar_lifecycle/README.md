# Sidecar Lifecycle

Intended lifecycle: Tauri starts one frozen Python sidecar with `--stdio`, owns its stdin/stdout/stderr and process handle, correlates request IDs, sends only allowlisted operations, and terminates/awaits the child when the application closes. Pass 08 verifies the Python process side of multiple requests and clean EOF termination; the Rust supervisor is not yet compiled/verified.
