# Lightweight GUI Development Host

Status: **ACTIVE PRIVATE DEVELOPMENT/TEST HOST — PASS 10**

This folder owns the constrained-workspace host for the canonical Conversation Foundry React GUI. It exists so the same host-agnostic GUI source can be compiled and exercised without a Rust/Cargo/Tauri build or a frozen Python sidecar.

## What this host does

- compiles the dependency-free canonical TypeScript slice into a temporary directory using `tsc`;
- serves the GUI on loopback only;
- bridges engine requests directly to the existing allowlisted `DesktopOperationDispatcher`;
- simulates native open-file, open-folder, save-path, drag/drop, reveal, and open-default events from explicitly configured fixture paths;
- records reveal/open-default requests instead of launching host applications;
- keeps compiler output and vendor runtime outside the project workspace.

## What this host is not

It is not the production desktop shell, not a remote web server, not a filesystem browser, and not evidence that the Tauri application has compiled or shipped. Production remains the sibling Tauri host.

The development host must never gain arbitrary Python execution, unrestricted browser filesystem access, or a non-loopback default merely for convenience.
