# Conversation Foundry Product Source Implementation Plan

Completed:

1. Pass 01 — custody -> bounded parser -> canonical model -> SQLite -> retrieval.
2. Pass 02 — streamed ingestion, rollback, FTS5 index/search, private export sampler.
3. Pass 03 — stable exact identity, observation history, legacy backfill, inventory, tags/folders/favorites, organization-filtered search.
4. Pass 04 — deterministic canonical ownership export/verification plus recovery backup/fresh restore.
5. Pass 05 — fresh-target canonical ownership reconstruction with semantic validation, exact logical parity, provenance, and FTS rebuild.
6. Pass 06 — one private old real ChatGPT export profile, direct ZIP ingestion, explicit observed rich-content projections, iterative deep-graph traversal, full real-dump import/re-import evidence, and mature-library migration fast path.

Recommended next source slice: use another real export generation if available to measure format drift. Otherwise harden canonical ownership export/import for bounded-memory operation on very large libraries while preserving format-v1 compatibility.
