# WORK LOG

## 2026-08-02 — Pass 04A: attachment and restore hardening

### WHAT I DID

- Added failure-first regression coverage for every confirmed Pass 04 defect.
- Added staged, all-or-nothing application operations for scalar edits plus multiple attachments.
- Added prepared attachment objects, transaction-aware metadata writes, promotion, discard, and compensation.
- Reworked restore around isolated staging, definition identity, durable phase markers, rollback, and startup recovery.
- Upgraded backup format from v2 to v3.
- Enforced global and field-level preview policy at render and endpoint boundaries.
- Replaced whole-request multipart buffering with bounded streaming into temporary files.
- Replaced whole-file browser downloads with chunked streaming.
- Added CSRF tokens, same-origin checks, Host validation, security headers, and loopback-only default binding.
- Added explicit `--allow-remote` and `--allow-definition-mismatch` danger overrides.
- Bumped the project to version 0.3.1.
- Rewrote the current handoff and numbered documentation to state guarantees and limits loudly.

### DONE

- Confirmed Pass 04 defects are fixed by focused regression tests.
- Existing CRUD, relationship, import, attachment, browser, generator, and CLI behavior remains under automated coverage.
- Final exact counts and fresh-archive results are recorded in `PASS_04A_HARDENING_REPORT.md`.

### NOT FINISHED

- Authentication, authorization, production network serving, cloud storage, malware scanning, advanced relationship UX, destructive migrations, platform generators, installers, licensing, and final buyer documentation remain unfinished.

### NEXT

- Implement join-aware relationship reads and searchable/paginated selectors as one tested vertical slice.

---

## 2026-08-02 — Pass 04: database-backed attachments

### DONE

- Added authoritative SQLite attachment metadata and safe local object storage.
- Added field-linked and general record attachments.
- Added browser upload, list, download, image preview, replacement, and deletion.
- Added required attachment handling, record cleanup, relationship-cascade cleanup, and a durable cleanup queue.
- Added integrity checks for missing, modified, orphaned, broken-link, and field-mismatch states.
- Added verified backup format v2 and metadata-only JSON/CSV boundaries.
- Added generated-project, installed-wheel, browser, policy, cleanup, backup, and regression tests.
- Added explicit subprocess timeouts.
- Bumped version to 0.3.0 and synchronized documentation.

### NOT DONE

- Cloud storage, malware scanning, image processing, OCR, binary ordinary import/export bundles, and automatic legacy attachment migration.
- Many-to-many relationships, join engine, searchable selectors, cyclic remapping, and destructive migrations.
- Authentication, FastAPI, native apps, computed fields, hooks, automation, reports, installers, and final license.

### NEXT

- Implement searchable and paginated relationship selectors plus relationship-aware filtering as Pass 05.

## 2026-08-02 — Pass 03A: release and import-safety stabilization

### DONE

- Replaced the stale version-pinned release-smoke ZIP path with dynamic artifact discovery.
- Made CI require exactly one generated release ZIP and matching checksum.
- Extended the truth audit to reject hardcoded versioned release artifact paths and missing release-smoke verification markers.
- Added regression coverage for dynamic CI artifact discovery.
- Changed append relationship imports to reject unresolved numeric source IDs by default.
- Added explicit `--allow-existing-relationship-ids` support to the main CLI, import script, sample-data loader, and Python API.
- Added tests for default rejection, full rollback, and deliberate same-database existing-ID reuse.
- Bumped current product and generated-runtime surfaces to version 0.2.1.
- Synchronized the primary handoff, import/export, product-boundary, release, and continuation documents.
- Added `PASS_03A_STABILIZATION_REPORT.md`.
- Verified 78 tests in the source tree and clean-extracted archive.
- Verified wheel build, isolated installation, installed relationship enforcement, default import rejection, and explicit existing-ID opt-in.
- Verified 219 unique release files with one exact manifest, safe paths, and a matching SHA-256 checksum.

### NOT DONE

- Remote GitHub Actions has not yet been observed.
- Ruff and mypy passing baselines are not locally claimed.
- Browser attachment controls and metadata remain unimplemented.
- Advanced relationships, destructive migrations, FastAPI, native desktop, authentication, installers, and licensing remain unfinished.

### NEXT

- Implement database-backed attachment metadata and browser upload/list/download/replace/delete controls as one tested vertical slice.

## 2026-08-02 — Pass 03: enforced relationships

### DONE

- Added explicit relationship target, display, and deletion metadata.
- Added cross-entity configuration validation.
- Added real SQLite foreign keys and relationship indexes for fresh databases.
- Added `RESTRICT`, `CASCADE`, and `SET NULL` behavior.
- Added loud migration refusal for old unconstrained tables.
- Added clear missing-target and restricted-delete repository errors.
- Added relationship-aware JSON, CSV, and sample-data import remapping.
- Added full rollback for unresolved references and loud cyclic-graph rejection.
- Added browser selectors and readable relationship labels.
- Converted Inventory and Lending into a working three-entity relationship example.
- Added focused relationship tests and raised the suite to 75 passing tests.
- Verified the packaged archive from a clean extraction: 75 tests, truth audit, working-core checks, wheel build, isolated installation, installed CLI database creation, and installed relationship enforcement all passed.
- Verified 218 unique release entries with an exact manifest, matching SHA-256, safe paths, and no forbidden runtime artifacts.
- Updated generated-project messages, health checks, diagnostics, manifests, buyer boundaries, and documentation.
- Bumped the feature version to 0.2.0.

### NOT DONE

- Many-to-many helpers, joins, nested editing, cyclic import remapping, selector search, and automatic table reconstruction remain unfinished.
- Browser attachment controls, computed fields, hooks, automation, full-text search, reports, authentication, native desktop, FastAPI, installers, and licensing remain unfinished.
- Remote CI and platform manual tests still need observation.

### NEXT

- Implement attachment metadata and browser upload/link/download/delete controls as one tested vertical slice.

## 2026-08-02 — Pass 02: stabilization and truth synchronization

### DONE

- Fixed duplicate release-manifest packaging.
- Added release ZIP checksum, path, duplicate-name, forbidden-artifact, and exact-manifest verification.
- Added wheel building and clean virtual-environment installation verification.
- Added project-truth auditing for version consistency, loud status sections, stale wording, and local Markdown links.
- Expanded CI with Python 3.11/3.12/3.13 tests, advisory Ruff/mypy checks, and release-smoke verification.
- Added packaging regression tests.
- Updated stale primary, component, example, and packaging documentation.
- Added `PASS_02_STABILIZATION_REPORT.md`.
- Verified a 216-file release archive with an exact manifest and matching SHA-256.
- Bumped the patch version to 0.1.1.

### NOT DONE

- Relationships, browser attachment controls, computed fields, hooks, automation execution, full-text search, reports, advanced migrations, authentication, native desktop, FastAPI, installers, and commercial licensing remain unfinished.
- Ruff and mypy were not available from the restricted local package index, so no local pass is claimed.
- Remote GitHub Actions has not been run from this archive.

### NEXT

- Implement explicit relationship metadata and enforcement as one tested vertical slice.
- Then integrate attachment metadata and browser controls.

## 2026-08-02 — Pass 01: working core implementation

### DONE

- Replaced the scaffold-only core with a real SQLite application engine.
- Added generic CRUD, validation, search, filtering, sorting, and pagination.
- Added transactional JSON/CSV imports and paged JSON/CSV exports.
- Added a working local browser CRUD interface and built-in themes.
- Added backup/restore, attachments, health checks, and diagnostics.
- Added a working standalone project generator.
- Converted core maintenance scripts from placeholders to working commands.
- Added sample data to all five examples.
- Replaced obsolete scaffold tests with functional tests.
- Rewrote primary handoff and status documentation.
- Bumped the package version from 0.0.0 to 0.1.0.

### NOT DONE

- Native desktop GUI, FastAPI, enforced relationships, computed fields, hooks, automation execution, reports, installers, and license selection remained unfinished.

### NEXT AT THE END OF PASS 01

- Stabilize packaging and documentation, then continue with relationships and attachment integration. Pass 02 completed the stabilization portion.
