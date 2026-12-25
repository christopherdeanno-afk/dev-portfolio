# Export Engine Handoff

Pass 05 runtime owners:

- export/verify: `51_PRODUCT_SOURCE/src/conversation_foundry/exporting.py`
- fresh logical reconstruction: `51_PRODUCT_SOURCE/src/conversation_foundry/canonical_import.py`

Current format: `conversation_foundry_canonical_export` version 1, containing exactly `manifest.json` and `canonical_library.json`.

The artifact is now reversible into a brand-new library. Reconstruction verifies archive integrity, validates the logical relationship graph, preserves exact canonical ownership state, records the canonical archive as new provenance, rebuilds FTS, and demands canonical-state digest parity before target promotion.

Do not describe it as an existing-library merge format, a cross-version compatibility guarantee, or a bounded-memory large-library format yet.
