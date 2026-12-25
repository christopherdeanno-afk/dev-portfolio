# Search Indexing QA Test Plan

Current required checks:

- zero-row library rebuild;
- row-count parity between canonical and indexed records;
- index version equality;
- presence of all maintenance triggers;
- later import remains current without full rebuild;
- stale/missing maintenance state is detectable;
- import-to-search integration returns expected canonical record.

Future checks must add corruption, migration, large-library, and packaged-runtime evidence.
