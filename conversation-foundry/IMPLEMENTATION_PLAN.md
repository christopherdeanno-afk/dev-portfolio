# Implementation Plan

## Completed verified development passes

- Pass 01: bounded synthetic import/storage/retrieval.
- Pass 02: streamed JSON import and local FTS search.
- Pass 03: stable exact identity/observations and tags/folders/favorites.
- Pass 04: canonical ownership export plus recovery backup/fresh restore.
- Pass 05: reversible canonical logical ownership reconstruction.
- Pass 06: one private old real ChatGPT-export compatibility hardening.
- Pass 07: Foundry Vault, universal local assets/storage locations, common-file extraction/search, storage-provider hooks.
- Pass 08: versioned Python desktop sidecar + Tauri/React/native-file architecture/source scaffold.
- Pass 09: documentation hardening/continuity only; no product feature addition.

## Strong next product targets

1. Canonical ownership portability for managed asset bytes and asset/message/conversation relationships, with fresh-library reconstruction independent of source SQLite.
2. When supplied, privately profile the richer ChatGPT dump containing actual image/audio/media payloads and implement only provider-specific recovery shapes observed in evidence.
3. On a Rust/Cargo/npm-equipped host, compile and verify the Tauri supervisor/native file workflows, then freeze/package the Python sidecar.

All targets remain bounded by `SYSTEM_BOUNDARIES.md`, `RELEASE_GATE.md`, and `DOCUMENTATION_DISCIPLINE.md`.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.
