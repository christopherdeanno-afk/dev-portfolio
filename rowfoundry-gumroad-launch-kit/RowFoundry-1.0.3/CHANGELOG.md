# Changelog

## 1.0.3 — 2026-08-02

### Added

- First RowFoundry release ZIP, built from the verified source tree.
- Buyer Quick Start tested from a fresh Python 3.11 virtual environment.
- Click-by-click Gumroad publishing guide, including terms URL, content-page,
  refund, and test-purchase steps.
- Product cover, two real browser UI screenshots, and an editable product-map
  diagram for the Gumroad page.

### Changed

- Rebranded the product, distribution, import package, CLI, generated runtime,
  release archive, documentation, and buyer assets as RowFoundry.
- Consolidated buyer onboarding and storefront preparation into the verified
  1.0.3 release archive.

## Pre-release engineering history — 2026-08-02

### Added

- Single-developer commercial EULA, 14-day Gumroad refund policy, buyer privacy notice, and best-effort support/update policy.
- Ready-to-paste $9.99 Gumroad listing copy with accurate local-first product boundaries.

### Changed

- Reframed the release as a Linux-verified, single-developer commercial source product.
- Kept Windows/macOS buyer-flow validation and hosted-service security explicitly out of scope.

### Initial release preparation

### Added

- The product packaging, import-package, command, release ZIP, and documentation foundations that now support RowFoundry.
- `V1_RELEASE_NOTES.md` and a current product-boundary document for the local-developer release.
- Required Ruff and strict mypy CI gates.

### Fixed

- Python 3.11 compatibility in the browser list view.
- Reproducible local development setup by explicitly requiring `setuptools>=68` when build isolation is disabled.
- Strict typing findings and source-tree checks that were confused by local tooling caches.

### Changed

- Reframed the product as a verified local-developer release. Commercial-sale clearance remains intentionally pending owner policy decisions.

## 0.3.1 — 2026-08-02

### DONE

- Added staged, all-or-nothing browser create/update operations across scalar values and multiple attachments.
- Added transaction-aware prepared attachment APIs and filesystem compensation.
- Upgraded backup/restore to format v3 with canonical application-definition identity.
- Added staged restore validation, rollback paths, durable phase markers, and startup recovery.
- Enforced global and field preview policy.
- Replaced whole-request upload buffering with bounded streaming temporary files.
- Replaced whole-file downloads with chunked streaming.
- Added CSRF, same-origin, Host, security-header, and loopback-default protections.
- Added explicit danger overrides for remote binding and definition-mismatch restore.
- Added Pass 04A failure-injection and security regression tests.
- Synchronized current documentation, status output, generator output, manifests, and release verification.

### NOT FINISHED

- Authentication, production hosting, cloud storage, malware scanning, advanced relationship UX, destructive migrations, platform generators, installers, licensing, and final buyer documentation remain unfinished.

### NEXT

- Join-aware relationship reads and searchable/paginated selectors.

## 0.3.0 — 2026-08-02

### Added

- Database-backed attachment metadata linked to records and configured file/image fields.
- Safe generated-name object storage with size, extension, MIME, image-signature, and SHA-256 checks.
- Browser upload, download, raster-image preview, replacement, and deletion.
- General record attachments and required field-linked attachments.
- Durable cleanup queue used by record deletion and relationship cascades.
- Missing, tampered, orphaned, broken-link, field-mismatch, and cleanup diagnostics.
- Backup format v2 with exact attachment binary verification and restore.
- Attachment-aware generated-project and isolated-install verification.
- `PASS_04_ATTACHMENTS_REPORT.md`.

### Changed

- `file` and `image` fields now store stable attachment IDs instead of arbitrary text paths.
- JSON and CSV exports now declare a metadata-only attachment boundary.
- Personal Records Manager is now the complete attachment example.
- Release subprocess tests now use explicit timeouts.
- Version increased from 0.2.1 to 0.3.0.

### Fixed

- Uploaded filenames containing control characters are rejected.
- Missing files in the cleanup queue remain visible instead of being silently accepted as deleted.

### Not included

- Cloud storage, malware scanning, binary JSON/CSV bundles, image processing, OCR, legacy attachment migration, many-to-many helpers, destructive migrations, authentication, FastAPI, native apps, installers, or final commercial licensing.

All notable changes to the RowFoundry are recorded here.

## 0.2.1 — 2026-08-02

### Fixed

- Replaced the stale hardcoded `0.1.1` release-smoke archive path with dynamic artifact discovery.
- Made CI require exactly one generated release ZIP and its matching checksum.
- Prevented append imports from silently matching unresolved database-local numeric relationship IDs to existing destination records.

### Added

- Truth-audit enforcement that rejects hardcoded versioned release ZIP paths.
- Regression coverage for dynamic CI release discovery.
- Explicit `--allow-existing-relationship-ids` support for reviewed same-database append imports.
- Tests for safe default rejection, transactional rollback, and explicit existing-ID opt-in.
- Pass 03A stabilization and import-safety report.

### Changed

- Updated current package, browser server, generated project, manifests, and documentation surfaces to version 0.2.1.
- Clarified that numeric `_id` values are not portable cross-database identifiers.
- Kept browser attachment integration as the next engineering vertical slice.

### Known incomplete areas

- Remote CI observation and Ruff/mypy baselines
- Browser attachment controls and metadata
- Many-to-many helpers, joins, nested editing, cyclic import remapping, selector search, and automatic table reconstruction
- FastAPI, native desktop, authentication, reports, installers, and commercial licensing

## 0.2.0 — 2026-08-02

### Added

- Explicit relationship metadata: target entity, target field, display field, and delete policy
- Cross-entity relationship configuration validation
- Real SQLite foreign keys and relationship indexes for new databases
- `RESTRICT`, `CASCADE`, and `SET NULL` deletion behavior
- Clear missing-target and restricted-delete repository errors
- Relationship-aware JSON, CSV, and sample-data import remapping
- Full transactional rollback for unresolved relationship imports
- Loud cyclic/self-referencing import rejection
- Browser relationship selectors and readable relationship labels
- Foreign-key health checks and relationship-aware logic-path diagnostics
- Working three-entity Inventory and Lending relationship example
- Pass 03 relationship report and focused relationship test suite

### Changed

- Existing unconstrained tables now fail loudly when a declared relationship requires table reconstruction.
- Generated applications now accurately advertise direct relationship support and its limits.
- The next implementation priority is browser attachment integration.

### Known incomplete areas

- Many-to-many helpers, joins, nested editing, cyclic import remapping, selector search, and automatic table reconstruction
- Browser attachment controls
- FastAPI, native desktop, authentication, computed expressions, hooks, automation, reports, installers, and commercial licensing

## 0.1.1 — 2026-08-02

### Fixed

- Prevented duplicate `RELEASE_MANIFEST.json` entries when packaging a previously packaged source tree.
- Made release manifests describe every ZIP file exactly once.
- Corrected stale continuation, work-log, example, component, and product-boundary wording.

### Added

- Release archive checksum, duplicate-name, path-safety, forbidden-artifact, and exact-manifest verifier
- Wheel build and clean virtual-environment installation verifier
- Project-truth audit for versions, loud handoff sections, stale phrases, documentation statuses, and Markdown links
- Release packaging regression tests
- Python 3.11/3.12/3.13 CI matrix
- Advisory Ruff and mypy CI job
- Extracted-release test and isolated-install CI job
- Pass 02 stabilization report

### Known incomplete areas

- Ruff and mypy have not been run locally in the restricted Pass 02 assembly environment.
- Remote CI execution still needs to establish the quality baseline.
- Relationships, browser attachment controls, advanced migrations, FastAPI, native desktop, authentication, installers, and commercial licensing remain unfinished.

## 0.1.0 — 2026-08-02

### Added

- Versioned JSON application-definition parser and validation errors
- SQLite schema initialization, metadata, indexes, WAL mode, and additive migrations
- Generic CRUD repositories with counts, clearing, search, filters, sorting, limits, and offsets
- Runtime validation for every declared storage field type
- Transactional JSON and CSV imports
- Paged JSON and CSV exports without a fixed record ceiling
- Verified ZIP backup and restore with SHA-256 and database integrity checks
- Attachment add/list/delete storage operations
- Health checks and logic-path diagnostics
- Full operational CLI
- Local browser CRUD interface with generated forms and built-in themes
- Standalone generated projects containing both the app package and vendored runtime
- Installed generated-app data-directory handling for Windows, macOS, and Linux
- Five runnable examples, fifteen runnable customization configurations, and sample data
- Functional scripts for setup, database initialization, sample data, import/export, backup, restore, clearing, renaming, testing, verification, and packaging
- Automated tests for the implemented core and browser interface

### Fixed

- SQLite restore now removes stale WAL/SHM sidecars before database replacement
- Restore validates ZIP paths, file hashes, and SQLite integrity before replacement
- Generated output refuses dangerous paths that could delete the source configuration
- Decimal and currency values use exact text storage rather than lossy floating-point affinity

### Known incomplete areas

- Final commercial license
- FastAPI generation
- Native desktop interface
- Enforced relationships and relationship controls
- Computed expressions
- Attachment integration in browser forms
- Destructive migration planning and rollback
- Authentication, reports, installers, signing, and updates
