# Query Engine Requirements

- Query only a current verified local FTS index.
- Parameterize SQL values and do not expose caller-controlled FTS operators through the bounded API.
- Reject empty/punctuation-only queries and invalid result windows.
- Preserve deterministic literal Unicode-token AND semantics.
- Permit optional exact message-role filtering.
- Permit optional tag, folder, and favorites filters derived from local organization tables.
- Return canonical identity needed to navigate back to stored conversations/messages.
- Keep future phrase/fuzzy/regex/code-aware syntax separate and explicit.
