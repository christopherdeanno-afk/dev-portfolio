# Roadmap

Status: **ACTIVE DEVELOPMENT ROADMAP — RELEASE BLOCKED**

Completed foundations:

- Pass 01: controlled source custody -> bounded parser -> canonical model -> SQLite retrieval.
- Pass 02: streamed large-export reader -> transactional import -> local FTS5 indexing/search -> private real-export sampler.
- Pass 03: stable library identity -> exact repeated-import reuse -> bounded legacy backfill -> inventory -> persistent tags/folders/favorites -> organization-filtered search.

Near-term provider-independent priorities:

1. canonical export and verified backup/restore into a fresh library;
2. recovery/corruption handling around portable library state;
3. richer deterministic metadata/content extraction where it does not depend on real-provider assumptions;
4. desktop read/search/organization experience after storage/recovery contracts stabilize.

Provider-specific priority remains blocked on real-export evidence. Do not claim current ChatGPT support until sanitized real-export structures are tested.

Longer-term areas remain physically scaffolded in the workspace and must be activated only with bounded contracts, tests, evidence, and updated truth documents.
