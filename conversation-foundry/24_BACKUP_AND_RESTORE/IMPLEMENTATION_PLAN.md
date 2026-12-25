# Backup and Restore Implementation Plan

Completed Pass 04:

1. create current-library SQLite online snapshot;
2. collect current source-custody files;
3. write versioned recovery manifest with hashes/sizes/canonical-state digest;
4. verify archive member set, safe paths, hashes, and SQLite integrity;
5. require a fresh restore target and extract into sibling staging;
6. verify restored source-custody references and library/canonical parity;
7. rebuild FTS index and recheck SQLite integrity;
8. atomically promote verified staging;
9. prove behavior with unit/integration/CLI and 750-conversation synthetic recovery evidence.
