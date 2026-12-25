# Canonical React Frontend Boundary

Status: **ACTIVE HOST-AGNOSTIC GUI SOURCE — PASS 10**

This is the canonical Conversation Foundry GUI source. Pass 10 moved GUI ownership out of the Tauri-specific directory so one UI can be hosted by both the lightweight development host and the production Tauri shell.

The GUI depends on `FoundryDesktopAPI`, not on Tauri, SQLite, Vault internals, arbitrary Python functions, or unrestricted filesystem APIs.

Current verified development-host workflows include connection health, Vault path selection/initialization, library refresh, conversation and asset listing, message search, selected-file ingestion, simulated drag/drop, save-path selection, and reveal/open-default requests.

Production-native operations remain adapter responsibilities in sibling `tauri_native_shell`. This folder must stay host-agnostic.
