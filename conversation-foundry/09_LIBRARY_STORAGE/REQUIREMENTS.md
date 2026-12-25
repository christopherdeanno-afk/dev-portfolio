# Library Storage Requirements

- Keep import receipts distinct from canonical conversation identity.
- Preserve source hash and provider/format route metadata without promoting hints into unsupported provider claims.
- Maintain transactional import behavior: an identity conflict or later parse failure must not leave partial rows from the current import.
- Enforce one bounded stable identity per `(provider, source_conversation_id)`.
- Preserve an observation row for every accepted import/conversation relationship, including exact reuse.
- Do not overwrite changed content under an existing stable identity until explicit version semantics exist.
- Additive legacy backfill may consolidate only proven exact duplicate records.
- Keep catalog counts deterministic and derived from persisted state.
- Keep foreign keys enabled and current helper connections explicitly closed.
