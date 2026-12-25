# 05 — Core Architecture Concepts

> **STATUS: WORKING CORE / PARTIAL PRODUCT**

Control path:

`CLI or local browser UI -> configuration loader -> GenericApplication -> SQLiteDatabase -> GenericRepository -> validation -> SQLite`

The configuration determines entities and fields. The database layer creates one table per entity. Internal record metadata uses `_id`, `_created_at`, and `_updated_at`. User-defined fields cannot use those names.

The engine fails explicitly on invalid configuration, invalid data, unknown entities, missing records, constraint violations, unsafe backups, and destructive commands without confirmation.
