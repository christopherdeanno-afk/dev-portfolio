# 08 — Multiple Entities and Relationships

> **STATUS: WORKING DIRECT RELATIONSHIPS WITH REAL SQLITE FOREIGN KEYS**

Each entity receives an independent SQLite table and repository. A relationship field connects one stored value in a source entity to one unique key in a target entity.

Canonical example:

```json
{
  "name": "borrower_id",
  "label": "Borrower",
  "type": "relationship",
  "required": true,
  "relationship": {
    "target_entity": "borrower",
    "target_field": "_id",
    "display_field": "name",
    "on_delete": "restrict"
  }
}
```

## DONE

- Cross-entity configuration validation
- Real SQLite foreign keys on new databases
- Relationship indexes
- `RESTRICT`, `CASCADE`, and `SET NULL`
- Clear missing-target and restricted-delete errors
- Browser selectors and readable list labels
- Relationship-aware JSON, CSV, and sample-data imports
- Source-ID remapping inside one transaction
- Full rollback on unresolved references

## Delete policies

- `restrict`: refuse to delete a target while source records still reference it
- `cascade`: delete referring source records automatically
- `set_null`: keep source records and set the relationship to null; the field must be optional

## Existing databases

SQLite cannot safely add all foreign-key constraints through a normal additive migration. When an existing table lacks the declared relationship constraint, initialization raises `RELATIONSHIP_MIGRATION_REQUIRED`.

That error is intentional. The engine will not claim a foreign key exists when it does not. Back up the database and either create a fresh database or write and review a table-reconstruction migration.

## Import limits and safety

Imports calculate an acyclic parent-first dependency order and remap source IDs. Cyclic and self-referencing dependency graphs are currently rejected before records are imported.

Unresolved numeric relationship IDs are rejected by default because `_id` values are database-local. Reviewed same-database append workflows may opt in with `--allow-existing-relationship-ids`. See `17_IMPORT_AND_EXPORT.md`.

## NOT DONE

- many-to-many junction generation
- automatic joins
- relationship-aware reporting
- nested create/edit forms
- selector search for very large target sets
- cyclic import remapping
- automatic table reconstruction

See the working example in `examples/inventory_and_lending`.
