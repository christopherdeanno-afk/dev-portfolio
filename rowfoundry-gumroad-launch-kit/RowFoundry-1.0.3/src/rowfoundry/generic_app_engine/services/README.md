# Services

> **STATUS: WORKING RUNTIME COMPOSITION AND HARDENED APPLICATION-LEVEL OPERATIONS**

`GenericApplication` loads a definition, resolves runtime paths, recovers interrupted restore markers, initializes the schema, and creates entity repositories.

`create_with_attachments` and `update_with_attachments` stage and validate all requested binaries before live mutation, use one database transaction for records and attachment metadata, promote staged objects, and compensate promoted files if the operation fails.

SQLite and the filesystem still lack one native transaction. These services provide the tested application-level guarantee; callers that bypass them must not claim equivalent multi-resource atomicity.
