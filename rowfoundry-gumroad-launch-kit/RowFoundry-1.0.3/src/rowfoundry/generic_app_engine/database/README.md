# Database

> **STATUS: WORKING SQLITE CORE WITH REAL DIRECT FOREIGN KEYS**

Creates one table per entity, internal metadata, indexes, relationship constraints, and safe additive migrations. New tables support `RESTRICT`, `CASCADE`, and `SET NULL` relationships.

Existing tables that lack required foreign keys raise `RELATIONSHIP_MIGRATION_REQUIRED`. Automatic table reconstruction, rename, drop, type conversion, and rollback are not implemented.
