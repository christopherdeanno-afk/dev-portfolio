# Export Truth

Status: **ACTIVE BOUNDED DEVELOPMENT CAPABILITY — NOT RELEASE VERIFIED**

`conversation_foundry_canonical_export` version 1 is deterministic for unchanged tested logical state and contains only canonical ownership state plus integrity metadata. Pass 05 adds fresh-target logical reconstruction from that archive.

The format deliberately excludes provider source custody, original import-observation history, FTS indexes, runtime logs, Russian Doll, and private development material. Reconstruction preserves the canonical archive itself as the new provenance and does not fabricate excluded history.

Current import is fresh-target only and materializes the v1 logical payload in memory. Existing-library merge, cross-version guarantees, attachments, customer-facing export formats, and packaged portability remain unverified.
