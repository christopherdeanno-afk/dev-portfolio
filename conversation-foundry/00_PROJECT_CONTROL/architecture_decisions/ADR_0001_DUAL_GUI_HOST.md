# ADR 0001 — One Canonical GUI, Production and Development Hosts

Status: **ACCEPTED — PASS 10**

## Decision

Conversation Foundry will maintain one canonical host-agnostic React GUI behind `FoundryDesktopAPI`.

- Production host: Tauri native shell + eventual supervised frozen Python sidecar.
- Development/test host: loopback-only lightweight Python HTTP bridge that invokes the same allowlisted `DesktopOperationDispatcher` and simulates native selections/events from explicit fixtures.

## Why

The constrained development workspace can exercise GUI and engine workflows without requiring the large Rust/Tauri/package toolchain, while production architecture remains native and unchanged.

## Consequences

Host-specific imports and filesystem/native actions must not leak into canonical GUI logic. Development-host results prove only the shared GUI/engine behavior they actually execute; native Tauri behavior requires separate native evidence.
