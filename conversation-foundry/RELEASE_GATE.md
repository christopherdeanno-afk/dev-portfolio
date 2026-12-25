# Release Gate

Decision: **BLOCKED — DEVELOPMENT CAPABILITIES ONLY**

Pass 07 materially improves local file/Vault behavior but does not make Conversation Foundry release-ready.

Major blockers:

- only one owner-supplied old ChatGPT export generation is real-provider verified;
- provider binary attachment recovery has not been tested against the owner's richer image/audio dump;
- image/audio/video understanding/extraction is not implemented;
- several common office/spreadsheet formats are detected/preserved but do not yet have verified text extraction;
- cloud, NAS, removable-drive, and remote-storage entries are contract hooks only, with no authentication/sync implementation;
- canonical ownership export v1 excludes universal asset/Vault bytes, so asset ownership is not yet canonical-format portable;
- PDF extraction now depends on `pypdf`; customer packaging, license inventory, isolated install, and platform compatibility are unverified;
- current recovery backup and Vault layout have no future cross-version migration guarantee;
- desktop GUI and customer-facing Vault workflows are not implemented;
- no product-wide privacy/security/offline/no-AI-runtime certification exists;
- no customer package, installer, release audit, or upgrade evidence exists.

`tools/test_navigation_integrity.py` completes its private full regression in Pass 09.5; this navigation evidence does not clear any customer/product release blocker.

- Pass 08 does not clear the desktop release gate: Rust/Tauri compilation, npm frontend build, frozen Python sidecar creation, platform packaging, lifecycle integration, signing and isolated customer install remain unverified.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.
