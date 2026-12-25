# Normalization Contract — Pass 01

For accepted pass-01 input, normalization must:

- preserve source conversation/message/node identities;
- preserve parent-node relationship and deterministic message sequence;
- preserve role and complete accepted text content;
- normalize accepted timestamps to UTC ISO-8601 strings;
- retain raw provider records for conversation and message provenance;
- generate stable-in-import canonical UUID5 identifiers;
- never convert unsupported content into an apparently successful empty record.

This contract is not yet frozen for long-term compatibility.
