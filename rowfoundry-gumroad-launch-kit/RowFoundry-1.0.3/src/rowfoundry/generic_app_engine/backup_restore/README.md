# Backup and Restore

> **STATUS: WORKING VERIFIED ZIP FORMAT V3 WITH DEFINITION IDENTITY, STAGING, ROLLBACK, AND RECOVERY**

Backups contain a consistent SQLite snapshot, managed attachment binaries, canonical application-definition identity, and per-file integrity metadata.

Restore rejects unsafe paths, duplicate members, undeclared files, tampering, incompatible application definitions, database integrity failures, missing expected tables/columns, and metadata/binary disagreement. Incoming state is staged and verified before replacement. Durable phase markers support rollback and startup recovery after interruption.

SQLite and the filesystem do not share one native transaction. The implementation is failure-injection tested but cannot guarantee immunity to every hardware, power-loss, antivirus, or filesystem behavior.

Ordinary JSON/CSV is not a binary attachment transfer method.
