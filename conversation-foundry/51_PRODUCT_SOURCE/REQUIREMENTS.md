# Conversation Foundry Product Source Requirements

- Keep executable runtime source isolated from Russian Doll/private evidence/tooling.
- Preserve typed fail-closed behavior for unsupported provider structures, identity conflicts, invalid archives, and unsafe restore targets.
- Keep import/storage/search/organization/export/recovery contracts provider-independent where possible.
- Avoid whole-export conversation-array materialization.
- Keep SQLite resources/transactions explicit and testable.
- Keep user organization attached to canonical conversation identity.
- Do not silently merge changed records under one identity.
- Canonical ownership export must represent logical user-owned state deterministically and exclude private development material, source-export custody, import observations, and derived FTS state.
- Recovery backup must verify declared members before restore, validate SQLite integrity and source-custody hashes, restore into a fresh target via staging, rebuild derived FTS state, and fail without overwriting an existing target.
- Treat current recovery backup as a current development schema/runtime contract until compatibility work proves broader support.
- Treat FTS5 availability as development-runtime evidence until packaged verification.
- Do not introduce network or AI runtime dependencies without explicit architecture/truth review.
- Every new capability requires bounded tests, evidence, and updated non-claims.

- Direct ChatGPT ZIP ingestion must stream exactly one `conversations.json` member without extracting arbitrary archive members.
- Provider rich-content handling must remain explicit by observed content type/part type; unknown future structures fail closed.
- Searchable text projections must not be described as lossless rendering; complete raw provider nodes remain the provenance source.
- Mature-library initialization must not re-hash the complete raw corpus on ordinary reads when migration state is already complete.
- Private real-export regression evidence must avoid retaining user message/title/ID values when structural facts are sufficient.
