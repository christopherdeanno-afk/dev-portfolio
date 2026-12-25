# 14 — Database and Migrations

> **STATUS: WORKING SQLITE CREATION, SAFE ADDITIVE MIGRATIONS, ENFORCED RELATIONSHIPS, AND INTERNAL ATTACHMENT METADATA; DESTRUCTIVE RECONSTRUCTION NOT IMPLEMENTED**

The engine enables SQLite foreign keys, WAL journal mode, and NORMAL synchronous mode. Each entity has one table with `_id`, `_created_at`, and `_updated_at` system columns.

Internal tables include:

- `_starter_kit_meta`;
- `_starter_kit_attachments`;
- `_starter_kit_attachment_cleanup_queue`.

Per-entity delete triggers remove attachment metadata and queue stored binaries. This also catches records deleted through relationship `CASCADE`.

## `init-db` can

- create missing entity and internal tables;
- create direct relationship foreign keys on new tables;
- create `RESTRICT`, `CASCADE`, and `SET NULL` behavior;
- add safe missing non-relationship columns;
- add nullable file/image ID columns;
- create search, relationship, unique, and attachment indexes;
- create attachment cleanup triggers;
- update engine metadata and configuration hash;
- run `PRAGMA foreign_key_check`;
- process pending attachment cleanup and report failures.

## Loud migration refusal

If an existing table lacks a newly declared relationship foreign key, the engine raises `RELATIONSHIP_MIGRATION_REQUIRED`. It does not add an unconstrained column and pretend the relationship exists.

Destructive table reconstruction is not automated in version 0.3.1. Field renames, type conversions, removals, entity removal, relationship target changes, and downgrade/rollback remain manual.

Pre-0.3 filesystem-only attachment folders are not automatically imported into `_starter_kit_attachments`.
