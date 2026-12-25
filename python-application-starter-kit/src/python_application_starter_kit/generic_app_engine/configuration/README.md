# Configuration

> **STATUS: WORKING VERSION-1 SCHEMA WITH CROSS-ENTITY RELATIONSHIP VALIDATION**

Loads UTF-8 JSON, validates application/entity/field identifiers, rejects duplicate names, validates supported field types, resolves relationship targets after all entities are parsed, and returns immutable dataclasses. Errors include stable codes and JSON-style paths.

Relationship fields require target metadata. Missing entities, missing fields, non-unique custom targets, invalid display fields, unsupported delete policies, and invalid `SET NULL` declarations fail before database work begins.
