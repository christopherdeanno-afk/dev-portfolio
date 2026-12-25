# Foundry Vault and Storage

Pass 07 activates this architecture as Conversation Foundry's local human-navigation and universal asset-storage boundary.

Core rule: **failure to understand/extract a file must not silently discard the file**. Preservation, detection, extraction, indexing, preview, and export are separate capability states.

SQLite identity/relationships remain authoritative. The Foundry Vault is human-readable storage/presentation and may contain regenerable projections. Logical asset identity is SHA-256 and is independent from one-or-many storage locations.

Implemented now: local managed copies, local external references, common-file bounded extraction/search, human conversation views, managed-byte integrity, Vault-aware recovery.

Planned only: cloud/NAS/removable providers, sync/cache/mirror behavior, multimedia understanding, canonical asset ownership portability.
