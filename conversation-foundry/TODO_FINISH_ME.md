# TODO - FINISH ME

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: DEVELOPMENT WORKSPACE; RELEASE REMAINS BLOCKED.

## Current next work

- [x] keep documentation discipline/audit current after every substantive future pass
- [ ] design canonical asset ownership/byte portability beyond recovery backup
- [ ] test the owner's richer real ChatGPT dump containing recoverable images/audio/media
- [ ] add provider-specific binary attachment recovery only from observed evidence
- [ ] implement and verify additional office/spreadsheet extractors where justified
- [ ] implement availability refresh/move handling for external-local locations
- [ ] keep remote/cloud connectors as hooks until separately implemented and evidenced
- [ ] package and verify the declared PDF dependency before any release claim
- [x] establish desktop GUI/native-file/sidecar architecture boundary before GUI polish
- [ ] compile and verify the Tauri sidecar supervisor bridge on a Rust-equipped host
- [ ] build polished customer GUI/Vault workflows later
- [x] optimize and run the complete `tools/test_navigation_integrity.py` relocation/tamper regression without weakening V4 coverage

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.
