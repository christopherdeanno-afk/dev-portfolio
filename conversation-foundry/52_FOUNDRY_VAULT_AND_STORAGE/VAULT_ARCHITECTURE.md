# Vault Architecture

`Foundry_Vault/` is created under a library and presents predictable human navigation: Inbox, Conversations, Files, Extracted Content, Projects, Tags, Exports, Backups, External Locations, and System metadata.

The Vault is not the database. Canonical IDs, SHA-256 asset identity, relationships, tags/folders/favorites, and import provenance remain in SQLite. Conversation Markdown files and human manifests are projections that can be regenerated.

Managed assets live under category directories in the Vault. External-reference assets remain at their external local path and receive location records instead of being copied.
