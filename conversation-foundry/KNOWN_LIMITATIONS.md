# Known Limitations

1. Real-provider compatibility is verified against one owner-supplied old ChatGPT dump only; current/future export shapes are not guaranteed.
2. Provider attachment/media pointer metadata is preserved from the verified dump, but automatic recovery/materialization of the referenced binary payloads is not implemented.
3. The richer owner dump containing actual images/audio/etc. has not yet been tested.
4. Image/audio/video files are currently preserved/classified only; OCR, image understanding, transcription, audio/video extraction, thumbnails, and media playback are not implemented.
5. DOCX/ODT/RTF/XLS/XLSX/ODS are detected/preserved but do not yet have verified content extraction.
6. PDF text extraction depends on `pypdf>=5.9,<6`; packaged-runtime dependency installation, third-party license audit, and cross-platform behavior remain unverified.
7. Extraction boundaries intentionally defer/fail on oversized or malformed content. Preservation can still succeed when extraction cannot.
8. Asset text FTS indexes only filename plus verified extracted text. No OCR/transcript/semantic-embedding search exists.
9. External-local references do not yet automatically detect moved drives/files or continuously refresh availability.
10. Cloud, remote, NAS, and removable-storage provider entries are architecture hooks only. No authentication, credential storage, synchronization, mirroring, caching, conflict handling, or remote availability checks are implemented.
11. Canonical ownership archive v1 excludes universal assets and Vault file bytes. Recovery backup includes the Vault, but canonical asset ownership portability remains future work.
12. Canonical import remains fresh-target only and canonical v1 logical payload processing is not bounded-memory for extremely large canonical archives.
13. Current recovery backup is a current-schema development format without forward/backward compatibility, encryption, incremental/differential backups, rotation/retention, or cloud transport guarantees.
14. Foundry Vault Markdown views and indexes are derived projections. Users may browse them, but the filesystem presentation is not authoritative identity/state and is not yet a stable public API.
15. Human Vault layout migration/versioning is not implemented.
16. Desktop GUI, packaged runtime, installer, customer release package, and broad accessibility verification remain unimplemented.
17. Product-wide privacy/security/offline/no-AI-runtime guarantees remain unverified even though current source static checks constrain known network/AI dependency surfaces.
18. The navigation-integrity regression is private development evidence only; Pass 09.5 completes it on this workspace, but this does not prove product correctness or release readiness.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Pass 10 now contains the Rust long-lived `call_engine` sidecar-supervisor source, but Rust/Cargo are unavailable here, so compilation/native execution/package behavior remains unverified and no native PASS claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.
