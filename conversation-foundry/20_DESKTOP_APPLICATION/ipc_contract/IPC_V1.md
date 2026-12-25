# Desktop IPC v1

Transport: newline-delimited UTF-8 JSON over sidecar stdin/stdout.

Rules:

- one request object per line;
- one response object per request;
- request size is capped at 1 MiB before JSON parsing;
- operation dispatch is an explicit allowlist, not reflection;
- stdout is protocol-only; diagnostics go to stderr;
- EOF means the native shell is gone and the sidecar exits normally;
- no TCP/HTTP listener is created;
- protocol/version mismatches fail closed;
- paths handed from desktop workflows must be absolute;
- `selection_origin` is audit metadata, not a cryptographic grant;
- native shell path authorization remains a separate trust-boundary responsibility.

Pass 08 verifies the Python endpoint and a subprocess lifecycle harness. The Rust/Tauri bridge that owns and multiplexes this protocol is still source scaffold and is not compiled/verified in this environment.
