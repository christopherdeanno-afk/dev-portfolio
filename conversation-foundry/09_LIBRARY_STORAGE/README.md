# Library Storage

Pass 07 extends canonical SQLite storage with `assets`, `asset_locations`, `asset_conversation_links`, `asset_message_links`, and a separate asset FTS index. Asset identity is SHA-256 based and physical storage location is modeled separately.

SQLite remains authoritative over the human-readable Vault projection.
