# Import and Export

> **STATUS: TRANSACTIONAL JSON/CSV IMPORT/EXPORT WITH ACYCLIC RELATIONSHIP REMAPPING**

Imports roll back completely on failure and exports page through all records. Source `_id` values are remapped to newly created target IDs for direct relationships.

Cyclic and self-referencing relationship dependency graphs are rejected loudly. Attachment payload integration is not implemented.
