# Search Indexing Handoff

Current index version: `1`.

The canonical SQLite tables remain source of truth. FTS rows are derived/rebuildable. Search must not proceed when `SearchIndexStatus.is_current` is false.

The first rebuild is explicit; verified triggers then maintain later canonical writes. Do not generalize current FTS5 availability to future customer packages without package/runtime evidence.
