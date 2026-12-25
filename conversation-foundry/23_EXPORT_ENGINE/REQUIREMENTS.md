# Export Engine Requirements

## Current verified bounded requirements

- Canonical ownership export derives only from current canonical/organization database state.
- Unchanged logical state emits deterministic payload ordering and deterministic archive bytes in the verified runtime.
- Manifest identifies format/version, payload member, payload SHA-256, and bounded logical counts.
- Verification rejects unknown/missing/duplicate members, unsupported format/version, invalid JSON, count mismatch, and payload-hash mismatch.
- Canonical export excludes preserved provider source exports, original import-observation history, FTS indexes, runtime logs, Russian Doll, and private development evidence.
- Canonical import accepts only a non-existing fresh target.
- Canonical import validates logical relationships and deterministic identity/fingerprint invariants before insertion.
- Reconstruction preserves exact canonical IDs and organization state, rebuilds FTS, verifies SQLite integrity and canonical-state SHA-256 parity, then promotes staging.
- The canonical archive itself becomes new reconstruction provenance; omitted provider import/source history is not invented.

## Still planned

Existing-library canonical merge/conflict semantics, bounded-memory canonical format handling, format evolution/cross-version guarantees, selective export profiles, plaintext/Markdown/JSON/HTML customer formats, attachments, redaction policy, desktop UI, and packaged portability.
