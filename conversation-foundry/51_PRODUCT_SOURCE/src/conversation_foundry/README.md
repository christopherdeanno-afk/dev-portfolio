# `conversation_foundry` Package

Status: **PASS 04 ACTIVE DEVELOPMENT PACKAGE**

Current bounded modules include:

- `custody.py` — source preservation and receipt/hash handling;
- `streaming_json.py` — bounded-memory top-level JSON array iteration;
- `providers/chatgpt.py` — controlled synthetic ChatGPT-style text profile parser;
- `normalization.py` / `models.py` — canonical records, provenance, export/backup summaries;
- `identity.py` — deterministic stable library identity and raw-record fingerprints;
- `storage.py` — SQLite persistence, identity/observation registry, bounded legacy backfill, catalog listing;
- `organization.py` — tags, nested folders, favorites;
- `search.py` — FTS5 index/search plus organization filters;
- `exporting.py` — deterministic canonical ownership export and verification;
- `backup.py` — current-schema recovery backup, verification, staged fresh-target restore, custody validation, and FTS rebuild;
- `pipeline.py` — import orchestration;
- `cli.py` — current developer CLI.

Real ChatGPT export compatibility, canonical logical import, cross-version/cross-platform recovery, packaging, and release readiness remain unverified and unclaimed.


Pass 06 adds the first real-provider evidence slice: direct ChatGPT ZIP ingestion, explicit handlers for observed rich-content structures, non-recursive deep mapping traversal, and a mature-library migration fast path. The compatibility claim is limited to the supplied old private dump.
