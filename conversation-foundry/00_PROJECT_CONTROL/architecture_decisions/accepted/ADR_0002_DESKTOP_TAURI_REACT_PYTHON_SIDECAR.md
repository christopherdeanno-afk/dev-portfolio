# ADR 0002 — Desktop Shell: Tauri + React + Frozen Python Sidecar

Status: Accepted for production direction; packaged build remains unverified.

## Decision

Conversation Foundry will preserve the existing Python engine as the product backend and place it behind a versioned desktop IPC boundary. The intended desktop shell is Tauri 2 with a React frontend. Production packaging will freeze the Python engine into a host-specific sidecar binary and bundle that sidecar with Tauri.

## Boundaries

- React owns presentation and user interaction.
- Tauri owns native dialogs, drag/drop integration, OS-default open/reveal operations, app lifecycle, and sidecar lifecycle.
- Python owns Conversation Foundry domain logic: imports, canonical data, SQLite, search, organization, Vault, assets, ownership export, and recovery.
- Python sidecar transport is stdin/stdout JSON-lines. No localhost HTTP port is required.
- Sidecar operations are explicit and versioned; arbitrary Python reflection/eval/shell execution is forbidden.
- Native file-manager implementations are not hardcoded to Thunar/Finder/Explorer commands; platform integration goes through Tauri/native facilities.
- Cloud/network storage remains outside this decision and is still hook-only.

## Why

This preserves the verified Python engine, gives the GUI a cross-platform native shell, avoids requiring customers to install Python, provides native file workflows, and prevents GUI implementation details from becoming domain-model dependencies.

## Evidence state

Pass 08 verifies the Python sidecar protocol and subprocess lifecycle in the development environment. Tauri/React source/configuration scaffold exists, but Rust/Cargo is not installed on this host, npm dependencies were not installed, the shell was not compiled, and no packaged executable/installer claim is made.
