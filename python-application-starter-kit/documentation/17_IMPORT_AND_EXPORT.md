# 17 — Import and Export

> **STATUS: WORKING TRANSACTIONAL JSON/CSV RECORD ROUND-TRIP WITH ACYCLIC RELATIONSHIP REMAPPING; ATTACHMENT BINARIES REQUIRE BACKUP/RESTORE**

JSON and CSV exports page through all records. Relationship source IDs are retained long enough to remap targets during import.

## Relationship import

Imports calculate a parent-first order, create targets, remap IDs, validate child targets, and commit the complete operation as one transaction. Unresolved relationships roll back everything.

Unresolved numeric IDs are rejected by default. A reviewed same-database append may use `--allow-existing-relationship-ids`. This override is not portable cross-database mapping.

Cyclic and self-referencing dependency graphs are rejected.

## Attachment boundary

Ordinary JSON and CSV exports:

- set file/image record fields to null in portable record data;
- include descriptive attachment metadata;
- include a loud `metadata_only` transfer warning;
- do not embed or copy binary files.

Ordinary JSON and CSV imports:

- do not recreate binary attachments;
- reject non-null direct file/image values;
- cannot satisfy required attachment fields without attachment-aware creation.

Use backup and restore for a complete database-plus-binaries transfer.

## NOT FINISHED

Binary attachment bundles for ordinary import/export, cloud transfer, cyclic relationship remapping, and merge conflict resolution are not implemented.
