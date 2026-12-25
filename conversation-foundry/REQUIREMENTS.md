# Requirements

## Product invariants active through Pass 07

- Preserve immutable source/provider evidence where the applicable ingestion contract requires it.
- Never silently drop a file solely because its content cannot be understood or extracted.
- Treat preservation, identification, extraction, indexing, preview, and export as distinct capabilities with distinct evidence.
- Identify logical local assets by content hash independently from filename and storage location.
- Permit multiple storage locations for one logical asset.
- Keep canonical SQLite identity/relationship state authoritative; human-readable Vault views must be regenerable.
- Validate conversation/message link targets before committing a managed asset copy.
- Verify managed-copy bytes by SHA-256 before and after recovery operations.
- Fail closed on symlink escape, path escape, missing managed bytes, hash mismatch, malformed bounded archive structures, and unsupported claims.
- Keep local/offline core behavior independent from future remote provider SDKs.
- Remote provider capability hooks must advertise `implemented=false` until actual connector behavior is built and evidenced.
- Private development evidence, Russian Doll infrastructure, owner raw dumps, credentials, private conversation content, and host-specific data must never enter customer deliverables.

## Pass 07 file/Vault requirements

- Create a predictable `Foundry_Vault/` with human navigation for Inbox, Conversations, Files, Extracted Content, Projects, Tags, Exports, Backups, External Locations, and System metadata.
- Preserve supported local regular non-symlink files either as verified managed copies or as explicit external-local references.
- Store content hash, filename, media type/category, size, extraction state, and locations.
- Support deterministic text extraction for the verified common-file set with resource boundaries.
- Preserve unsupported/malformed binary content without fabricating extracted text when safe ingestion succeeds.
- Index filenames and verified extracted text in a separate local FTS surface.
- Include current Vault files in recovery backup and verify managed assets after restore.
- Leave explicit architecture hooks for cloud/network/removable storage without coupling them to core asset identity.

## Documentation and continuity invariant

- A substantive change is incomplete until the owning local docs, evidence/handoff, affected ancestor/root truth, and machine project-control records agree with the observed state.
- Planned scaffold may remain explicitly planned; activated behavior must not remain mislabeled as planned-only.
- Every generated `START_HERE.md` must expose the standing documentation duty.
- Documentation consistency checks never substitute for product/release evidence.
