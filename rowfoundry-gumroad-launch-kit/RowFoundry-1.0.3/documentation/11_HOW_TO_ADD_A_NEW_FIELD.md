# 11 — Add a New Field

> **STATUS: WORKING FOR ADDITIVE CHANGES**

Add the field to the entity's `fields` array, validate the config, then run `init-db`. The engine adds the missing SQLite column and applicable index.

Do not use this process to rename a field, change its type, or remove it. Those are destructive migrations and are not automated.
