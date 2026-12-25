# Search Indexing Requirements

- Index only canonical library data, never private Russian Doll/evidence material.
- Expose index version/currentness explicitly.
- Refuse knowingly incomplete query results when index state is stale.
- Provide a deterministic rebuild from canonical source-of-truth tables.
- Maintain later canonical inserts/updates/deletes transactionally once index maintenance is installed.
- Keep FTS implementation replaceable behind product-source interfaces.
- Do not claim packaged-platform availability from development-machine SQLite FTS5 evidence.
