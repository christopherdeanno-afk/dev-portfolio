# Search Indexing Implementation Plan

Completed in Pass 02:

1. add FTS5 title/message virtual tables;
2. add index metadata/version;
3. add full rebuild;
4. add count/version/trigger status checks;
5. add insert/update/delete maintenance triggers;
6. add unit + import-to-search integration tests.

Next:

- index recovery/corruption tests;
- explicit index migration/version upgrade behavior;
- larger library timing/size benchmarks;
- later indexes for code, links, attachments, tags, notes, and other canonical surfaces.
