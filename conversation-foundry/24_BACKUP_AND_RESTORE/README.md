# Backup and Restore

Pass 07 recovery backup now preserves the current `Foundry_Vault/` tree in addition to prior current-schema database/source-custody material. Restore validates archive hashes, SQLite integrity, and registered managed asset bytes, then regenerates human conversation views/search state before promotion.

This remains a current-schema development recovery format, not the canonical ownership format and not a cross-version guarantee.
