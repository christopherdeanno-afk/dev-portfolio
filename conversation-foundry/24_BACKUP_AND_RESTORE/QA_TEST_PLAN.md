# Backup and Restore QA Test Plan

Current Pass 04 checks:

- backup contains SQLite snapshot and preserved source payload/manifests;
- output-inside-library boundary is refused;
- tampered member is rejected;
- existing restore target is refused and left unchanged;
- original temporary library can be deleted before restore;
- fresh restore preserves import/catalog/identity/organization data;
- preserved source hashes and tested read-only state survive;
- restored FTS index is rebuilt/current and search returns expected content;
- canonical logical-state digest and library summary match backup manifest;
- SQLite integrity is `ok` after restore;
- generated 750-conversation / 2,250-message recovery campaign passes.
