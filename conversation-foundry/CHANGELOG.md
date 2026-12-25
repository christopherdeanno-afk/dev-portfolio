# Changelog

## 2026-08-09 — Initial V4 development workspace

- Instantiated the supplied Conversation Foundry file tree: 1,493 directories
  and 332 declared files.
- Marked all non-implemented source, policy, schema, and documentation material
  as planned scaffolding rather than unsupported product claims.
- Added private Russian Doll V4 navigation infrastructure: configuration,
  engine, no-context guide, canonical generated maps, and relocation/tamper
  regression coverage.
- Added root project truth, product vision, system-boundary, handoff, evidence,
  workflow, and release-state documentation.
- Verified V4 navigation integrity; product and release scope remain blocked.
- Restored the full V4 scoped-tree depth of 10 after identifying that a temporary
  depth-one configuration would conceal descendant branches from generated maps.

## 2026-08-09 — Pass 01 bounded functional vertical slice

- Added `51_PRODUCT_SOURCE/` after implementation exposed the lack of an
  importable executable source boundary in the original conceptual topology.
- Added a stdlib-only Python runtime package for source custody, controlled
  synthetic ChatGPT-style parsing, canonical normalization, SQLite persistence,
  retrieval, and a developer CLI.
- Added minimal and branching controlled fixtures.
- Added fail-closed tests for malformed/non-text content and symlink source
  handling.
- Added static source checks for known AI-runtime and network-library imports;
  these checks are bounded evidence and not product-wide guarantees.
- Corrected custody semantics so provider/format values are route hints until
  parser acceptance establishes the verified bounded profile.
- Release remains blocked and real ChatGPT compatibility remains unclaimed.
- Final active-workspace Russian Doll fullpass closed green at 1,500 managed
  folders. The auxiliary full-copy relocation/tamper regression remained
  incomplete because it exceeded the available execution window; no result is
  claimed for that auxiliary check.

## 2026-08-09 — Pass 02 streamed-import and local-search foundation

- Replaced provider whole-file `json.load` behavior with a top-level object-array streaming reader.
- Refactored parser/normalizer/storage flow to consume iterables and avoid materializing the complete export conversation array.
- Added malformed JSON boundary tests, duplicate-node rejection, parent-cycle rejection, generated multi-chunk import coverage, and mid-stream transaction rollback verification.
- Fixed SQLite connection lifecycle so helper operations explicitly close connections.
- Added private `chatgpt_export_probe.py` tooling that profiles or extracts selected records from raw JSON or an export ZIP containing `conversations.json` without loading the complete array into memory.
- Added a streamed-reader benchmark; in this environment a ~50x source-size increase produced ~1.013x traced Python peak allocation for the reader benchmark.
- Added SQLite FTS5 indexes for conversation titles and message text, index-version/currentness checks, and six maintenance triggers.
- Added bounded local message/title search, role filtering, snippets, ranking, and stale-index refusal.
- Added CLI commands to rebuild the search index and search messages/titles.
- Expanded the closure harness to 35 passing tests across 12 files.
- Renamed static dependency-surface tests so they describe current source rather than Pass 01 only.
- Real ChatGPT compatibility, packaged-runtime FTS5 availability, privacy/offline/no-AI certification, GUI, packaging, and release remain unclaimed.
- Pass 02 Russian Doll active-workspace closure reached 1,501 managed/discovered folders with zero reported navigation issues at max depth 10.
- The auxiliary full-copy navigation-integrity regression was attempted after navigation-purpose configuration changes but did not complete within a 240-second execution window; no pass/fail result is claimed.


## 2026-08-09 — Pass 03 stable library identity and organization foundation

- Added deterministic stable conversation identity for the current bounded profile using provider + source conversation ID, plus canonicalized raw-record SHA-256 fingerprints.
- Added import observation history so exact repeated/overlapping imports reuse canonical conversations without losing evidence that the source was observed again.
- Added repeated full-source import linkage by source hash.
- Added fail-closed changed-content identity conflicts and duplicate-identity-in-one-import rejection; no guessed version/merge behavior was introduced.
- Added bounded Pass 01/02 identity backfill: exact legacy duplicate rows consolidate while preserving observations; conflicting legacy rows block automatic consolidation.
- Added library summary/import/conversation inventory APIs and CLI surfaces.
- Added persistent normalized tags, nested folders with cycle/occupancy guards, and favorites attached to canonical conversation identity.
- Added organization persistence across exact re-import and tag/folder/favorites filters for local message/title search.
- Expanded closure coverage to 50 passing tests across 17 test files, including private export-probe tests, with `ResourceWarning` promoted to an error.
- `tools/test_navigation_integrity.py` is explicitly deferred by user for Pass 03 and receives no PASS/FAIL claim.
- Real ChatGPT compatibility and release readiness remain blocked and unclaimed.

## 2026-08-09 — Pass 04 canonical export and recovery backup/restore foundation

- Added deterministic canonical ownership export containing current canonical conversations/messages, stable identities, tags, folders, assignments, and favorites.
- Added canonical manifest/payload SHA-256 verification, exact member-set validation, count validation, and tamper rejection.
- Explicitly excluded source custody, import observations, FTS indexes, logs, Russian Doll, and private development material from the canonical export.
- Added current-schema recovery backup using a consistent SQLite online-backup snapshot plus current `source_exports/` files.
- Added recovery manifest with library summary, canonical logical-state digest, restore contract, and per-member SHA-256/size/read-only metadata.
- Added strict backup verification and tamper rejection.
- Added fail-closed restore to a non-existing fresh target through staging; existing targets are not modified.
- Added restored source-custody verification, summary/canonical-state parity, FTS rebuild/currentness verification, and post-restore SQLite integrity checks.
- Added CLI commands for canonical export/verification and backup creation/verification/restore.
- Expanded closure coverage to 59 passing tests across 22 test files with `ResourceWarning` promoted to an error.
- Added a generated 750-conversation / 2,250-message recovery campaign that deletes the original temporary library before restoring and re-searching it.
- Real-provider compatibility, canonical logical import, cross-version backup compatibility, customer packaging, and release readiness remain unclaimed.
- `tools/test_navigation_integrity.py` is explicitly deferred by user for Pass 04 and receives no PASS/FAIL claim.


## 2026-08-09 — Pass 05 reversible canonical ownership import

- Added fresh-target logical reconstruction from `conversation_foundry_canonical_export` version 1.
- Added semantic validation of canonical conversation/message/identity/tag/folder/assignment/favorite relationships beyond archive hash/count checks.
- Added deterministic identity/fingerprint validation and folder-cycle/sibling-name validation before reconstruction.
- Preserved the canonical archive itself as new source provenance while explicitly not fabricating omitted provider import/source-custody history.
- Added staged reconstruction, SQLite integrity checks, FTS rebuild/currentness checks, canonical-state SHA-256 parity, and fail-closed existing-target refusal.
- Added `import-canonical` CLI support.
- Corrected library provider inventory semantics to derive from canonical conversations rather than import transport provenance.
- Added empty-library reconstruction, semantic-corruption rejection, provenance, CLI and byte-identical re-export tests.
- Added a generated 500-conversation / 1,500-message canonical round-trip campaign that deletes Library A before reconstructing Library B.
- Real-provider compatibility, canonical existing-library merge, bounded-memory canonical v1 handling, cross-version guarantees, customer packaging, and release readiness remain unclaimed.
- `tools/test_navigation_integrity.py` remains explicitly user-deferred and receives no Pass 05 PASS/FAIL claim.

## 2026-08-09 — Pass 06 private real ChatGPT export compatibility

- Used one owner-supplied private old ChatGPT export ZIP as real-provider evidence without retaining private conversation text/IDs in the workspace.
- Added direct ZIP `conversations.json` streaming to the ChatGPT importer.
- Added explicit handlers for nine observed content types and four observed multimodal part types, preserving raw nodes and deterministic searchable projections.
- Replaced recursive mapping traversal with iterative traversal after real large conversations exposed recursion-depth failures.
- Imported the complete private dump: 195 conversations / 48,300 messages; SQLite integrity and FTS current.
- Verified exact re-import reuses all 195 canonical conversations while retaining separate observations.
- Added a mature-library schema-preparation fast path after real scale exposed repeated raw-record hashing overhead.
- Expanded closure to 75 passing tests across 26 files.
- Real-export compatibility remains narrowly scoped to the supplied old dump; universal/current ChatGPT compatibility is not claimed.


## 2026-08-09 — Pass 07 Foundry Vault and universal asset foundation

- Added `Foundry_Vault/` as a human-navigable local storage/presentation surface while keeping SQLite authoritative.
- Added regenerable provider conversation Markdown views and generated conversation index.
- Added SHA-256 universal asset identity, asset/location/link registry, local managed-copy and external-reference policies, asset FTS search, and managed-byte integrity checks.
- Added deterministic common-file extraction for TXT/Markdown/JSON/JSONL/CSV/TSV/HTML/XML/source/EPUB plus PDF extraction through declared `pypdf>=5.9,<6`.
- Added explicit preservation-without-fake-extraction behavior for images/audio/video/unknown binaries and failure/deferred states for malformed/oversized inputs.
- Added EPUB archive resource limits and hostile oversized-member regression coverage.
- Added storage-provider capability hooks for major cloud/remote providers without implementing network/authentication behavior.
- Extended recovery backup/restore to preserve Vault files and verify registered managed asset bytes.
- Reused the owner private old ChatGPT dump only outside the workspace to verify 195/195 conversation Markdown projection and a 195-entry Vault index over the real 48,300-message library.
- Closure suite reached 89 passing tests across 29 test files.
- `tools/test_navigation_integrity.py` remains deferred by user and was not run.

## 2026-08-09 — Pass 08 desktop integration and sidecar foundation

- Accepted React + Tauri 2 + frozen Python sidecar as the intended production desktop architecture while preserving the Python domain engine.
- Added versioned `conversation_foundry.desktop_ipc` v1 over bounded stdin/stdout JSON-lines; no localhost HTTP/TCP service is introduced.
- Added explicit allowlisted desktop operations for library/search/assets/Vault/ownership/recovery capabilities.
- Added multi-request sidecar process handling, fail-closed protocol errors, absolute desktop-path handoff validation, and clean EOF shutdown.
- Verified a selected/dropped local file can traverse the sidecar into the existing managed Vault asset path and be searched.
- Added Linux/Windows/macOS native-file integration contracts without hardcoding a particular Linux file manager such as Thunar.
- Added Tauri 2 + React source/config scaffold with native-dialog, drag/drop and opener hooks, CSP/capability boundaries, and an external Python sidecar declaration.
- Added host-targeted PyInstaller sidecar build tooling and `desktop-sidecar-build` optional dependency (`pyinstaller>=6.22,<7`).
- The Tauri source intentionally reports its Python engine bridge as unavailable because Rust/Cargo is absent on this execution host; npm dependencies were not installed and no desktop package was built.
- Current retained closure count is 104 passing tests across 33 test files with zero failed files.
- `tools/test_navigation_integrity.py` remains user-deferred and was not run.

## 2026-08-09 — Pass 09 documentation hardening and continuity

- Added project-root documentation definition-of-done and CLI reference.
- Added machine documentation consistency audit.
- Hardened generated per-folder START_HERE with standing documentation duty and updated future templates.
- Reconciled stale root/control/local subsystem documentation discovered after Pass 08.
- Activated new-pass/closure/documentation checklists.
- No customer product feature was added; Pass 08 remains the product capability baseline.
- `tools/test_navigation_integrity.py` remains user-deferred and is not run/claimed.

## 2026-08-09 — Pass 09.5 targeted navigation regression fix

- Reworked only the private navigation-regression harness; Russian Doll V4 engine remains unchanged.
- Added default full/explicit `--full` and clearly bounded `--fast` preflight modes.
- Added numbered progress, configurable 30-second-default heartbeats, and per-phase/total timings.
- Reused one relocated workspace and consolidated generated-artifact mutation detection into one complete verify + one repair refresh + one final complete verify.
- Preserved full max depth, all managed folders, relocation, root-purpose contract tamper, four exact generated-artifact mismatch assertions, and fail-closed verifier behavior.

## Pass 10 — lightweight GUI development host

Pass 10 activates the existing desktop scaffold around one canonical React GUI. The canonical GUI now lives under `20_DESKTOP_APPLICATION/runtime_shell/react_frontend` and consumes `FoundryDesktopAPI`. A new justified leaf, `runtime_shell/development_host`, provides a loopback-only constrained-workspace host that compiles the dependency-free TypeScript slice to temporary output and bridges engine operations to the existing allowlisted `DesktopOperationDispatcher`.

The sibling Tauri source consumes the same canonical application through a Tauri-specific adapter. Production direction remains Tauri + frozen Python sidecar. Rust/Cargo are unavailable here; the Rust `call_engine` bridge still reports unavailable and no native compile/package claim is made.

Pass 10 does not broaden cloud, provider-media, canonical-asset-ownership, installer, or release claims.

## Pass 10 closure

Activated one canonical host-agnostic React GUI, a private lightweight development host, and Tauri adapter reuse of that GUI. Added five net retained tests; active-workspace total is 109.

## Pass 10 production supervisor source

The existing Tauri source home now contains a long-lived Rust `call_engine` supervisor implementation that uses the configured sidecar/protocol contract. Static source-contract tests pass here; Cargo/native execution remains a separate user-host validation gate.
