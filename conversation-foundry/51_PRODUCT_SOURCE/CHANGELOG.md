# Product Source Changelog

## Pass 01

- Added first executable stdlib Python package.
- Added source custody, synthetic provider parser, canonical records, SQLite persistence/retrieval, and CLI.

## Pass 02

- Added `streaming_json.py` and switched provider parsing to streamed top-level records.
- Refactored normalization/storage to consume iterables.
- Fixed SQLite connection closure.
- Added graph validation hardening.
- Added `search.py` with FTS5 index management, maintenance triggers, status checks, and bounded queries.
- Added CLI search/index commands.

## Pass 03

- Added stable exact conversation identity and import observations.
- Added exact repeated/overlap reuse and changed-content conflict refusal.
- Added bounded legacy identity backfill/consolidation.
- Added library inventory, tags, nested folders, favorites, and organization-aware search filters.

## Pass 04

- Added deterministic canonical ownership export and verification.
- Added current-schema recovery backup creation and verification.
- Added staged fresh-target restore with member/hash checks, SQLite integrity checks, source-custody validation, logical-state parity validation, and FTS rebuild.
- Added export/backup/restore CLI commands and dedicated tests.
- Fixed new backup SQLite resource handling before closure.

## Pass 06

- Added real-observed ChatGPT JSON/ZIP import profile and direct ZIP streaming.
- Added explicit content projections for nine observed content types and four multimodal part types while preserving raw nodes.
- Replaced recursive mapping traversal with iterative traversal.
- Added `import-chatgpt-export` CLI route while preserving the synthetic compatibility route.
- Added mature-library identity-migration fast path to avoid repeated full-corpus raw-record hashing.
- Added real-export, deep-graph, ZIP, rich-content, and storage fast-path regressions.
