# Query Engine Handoff

Keep the current query grammar intentionally narrow. Organization filters are exact local relational filters layered around the FTS result, not AI classification.

Do not make raw FTS syntax user-addressable without an explicit parser/escaping/security contract and dedicated tests.
