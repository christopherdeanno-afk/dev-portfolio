# System Boundaries

Development infrastructure and the future customer product remain separate.

- Russian Doll, private notes/prompts, internal evidence, experiments, owner real exports, and host-specific material are development-only and must never enter customer deliverables.
- Customer delivery must be built as a clean, separately verified package.
- A declared trust, format, integrity, storage, or safety boundary must fail closed when it cannot be verified.
- A directory name, capability registry entry, file extension, or preserved byte stream is never by itself a support claim.
- The canonical SQLite library is authoritative for Conversation Foundry identity/relationships. `Foundry_Vault/` is a human-readable storage/presentation surface whose generated views may be rebuilt.
- Universal asset identity is separated from physical location. One SHA-256 asset may have managed, external, or future remote locations.
- Local managed/external storage is implemented. Cloud/network/removable provider entries are hooks only and must not introduce network behavior into the core until separately implemented and evidenced.
- Preservation is independent from interpretation: a file may be safely preserved even when extraction is unavailable, deferred, or failed.
- PDF extraction introduces a declared third-party dependency (`pypdf>=5.9,<6`). Dependency packaging/license/release review is separate from development-source functionality.
- Canonical ownership export v1 does not yet own universal asset bytes; recovery backup and canonical ownership are distinct mechanisms.

- Pass 08 desktop boundary: React is presentation; Tauri owns native OS integration and sidecar lifecycle; Python owns domain logic/storage/Vault. The sidecar transport is stdio JSON-lines, not a localhost service. Frontend capabilities must not expose unrestricted filesystem or direct arbitrary sidecar execution.
