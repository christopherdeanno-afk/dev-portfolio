# Backup and Restore Handoff

Runtime owner: `51_PRODUCT_SOURCE/src/conversation_foundry/backup.py`.

Format: `conversation_foundry_recovery_backup` version 1.

Restore is intentionally fresh-target only. It is an operational recovery path for the current development schema, not a logical canonical migration contract. The separate canonical ownership export remains create/verify only in Pass 04.
