# Acceptance Criteria

## Pass 01 — bounded synthetic import vertical slice

Accepted when all are true:

- source copy hash and size equal the input source;
- source bytes/hash remain unchanged after import;
- custody manifest uses route hints rather than unverified provider claims;
- minimal synthetic fixture produces exactly one conversation and three messages;
- branching fixture preserves all tested text nodes and parent relationships;
- non-text content is rejected explicitly;
- malformed top-level structure is rejected explicitly;
- canonical records preserve required normalized fields and raw provider records;
- SQLite persists and retrieves messages in deterministic sequence;
- SQLite integrity check reports `ok`;
- developer CLI can import and retrieve the controlled fixture;
- static known-AI/network import-surface tests pass.

## Pass 02 — streamed import + local search foundation

Accepted when all are true:

- top-level JSON arrays are consumed through the streamed reader rather than whole-file `json.load` in the provider parser;
- streamed reader accepts UTF-8/BOM, nested objects/arrays, escaped strings, and chunk-crossing records without value loss in tested cases;
- malformed/unclosed/trailing-comma/trailing-garbage/non-object top-level cases fail explicitly;
- a generated source larger than 64 KiB imports 200 conversations and 200 messages correctly;
- a later unsupported streamed record causes zero committed import/conversation/message rows for that failed import;
- duplicate resolved mapping-node IDs and tested parent cycles fail explicitly;
- storage tests run with `ResourceWarning` escalated and no unclosed database warning remains;
- private export profiling/extraction tests pass for both raw JSON and ZIP-member sources;
- profile output omits tested title/ID/message-text sentinel values;
- exact sampler reproduces selected decoded JSON records and writes a checksum manifest;
- SQLite FTS5 can build title/message indexes for the controlled development library;
- index status requires current index version, matching canonical/indexed row counts, and all maintenance triggers;
- later imports after rebuild remain indexed without a full rebuild in tested cases;
- message search is case-insensitive under current FTS tokenizer behavior and returns expected snippet/content/role/sequence data;
- bounded role filters and title search pass;
- punctuation-only queries fail; caller-supplied FTS operators are not passed through as advanced query syntax;
- missing/stale index state is refused until repaired/rebuilt;
- import-to-search integration passes;
- complete Pass 02 harness passes all current tests;
- Russian Doll refresh/verify/doctor pass after documentation closure.

These criteria do not authorize a customer release or a real-provider support claim.
