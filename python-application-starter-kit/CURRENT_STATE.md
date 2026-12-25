# CURRENT STATE — VERSION 0.3.1

> # DONE: A WORKING, HARDENED LOCAL APPLICATION CORE EXISTS.
>
> # BROKEN IN 0.3.0 AND FIXED IN 0.3.1: PARTIAL BROWSER COMMITS, DESTRUCTIVE FAILED RESTORES, DEFINITION-BLIND RESTORES, IGNORED PREVIEW POLICY, BUFFERED FILE TRANSFER, AND MISSING LOCAL WEB REQUEST PROTECTION.
>
> # NOT FINISHED: PLATFORM FEATURES, AUTHENTICATION, ADVANCED RELATIONSHIPS, DESTRUCTIVE MIGRATIONS, AND COMMERCIAL RELEASE WORK.
>
> # NEXT: RELATIONSHIP QUERY UX AND THEN DESTRUCTIVE-MIGRATION DESIGN, UNLESS A NEW REVIEW FINDS A HIGHER-PRIORITY CORRECTNESS DEFECT.

**Version:** 0.3.1 Pass 04A hardening release  
**Product status:** working incomplete product  
**Primary deployment boundary:** trusted local machine, loopback browser interface

## DONE — VERIFIED IMPLEMENTATION

- JSON configuration loader and validator.
- SQLite schema creation and additive migrations.
- Generic CRUD repositories and services.
- Direct foreign-key relationships with `RESTRICT`, `CASCADE`, and `SET NULL`.
- Relationship-aware import ordering, remapping, rollback, and explicit existing-ID opt-in.
- Local browser CRUD and relationship selectors.
- Database-backed attachment metadata and managed local object storage.
- General and field-specific attachments.
- Upload, download, preview, replace, delete, verify, backup, and restore.
- Staged validation before live attachment changes.
- One application-level operation for scalar edits plus multiple attachment changes.
- Compensation when filesystem promotion fails.
- Streamed multipart upload parsing and chunked downloads.
- Global and field-level preview-policy enforcement.
- CSRF tokens, same-origin checks, Host validation, security headers, and loopback-only default binding.
- Backup format v3 with package name, definition hash, schema identity, database validation, file verification, rollback, durable restore marker, and startup recovery.
- Standalone generated projects and isolated wheel installation.
- Exact release archive manifest and checksum verification.

## GUARANTEES — WHAT 0.3.1 NOW MEANS

A rejected multi-file browser request does not intentionally keep earlier scalar or attachment changes from that request.

Restore stages and validates incoming state before replacement. If a tested replacement step fails, the runtime attempts to restore the prior database and attachment tree. Interrupted restore markers are inspected during initialization and recovered according to their recorded phase.

A backup from the same package name but a different application definition is rejected by default.

Preview-disabled attachments are neither embedded in rendered HTML nor served by the preview endpoint.

## PARTIAL — IMPORTANT LIMITS

- SQLite and the filesystem still cannot participate in one native atomic transaction. Safety is implemented with staging, compensation, durable state, and recovery.
- Recovery is designed and failure-injection tested, but power loss and filesystem behavior vary by operating system and storage device.
- Browser uploads are streamed into temporary files, but limits are fixed development-server limits rather than configurable production quotas.
- Non-image MIME checks are declared/derived policy checks, not forensic content detection.
- Relationship selectors are capped, unpaginated, and query records individually.
- Direct relationships work; many-to-many modeling helpers and join-oriented query APIs do not.
- CSRF/origin/host protections exist; authentication, authorization, sessions, and audit identity do not.
- Remote binding remains an explicit danger mode.

## NOT FINISHED

- Authentication and permissions.
- Production-grade network serving.
- Cloud storage adapters and malware scanning.
- Searchable/paginated relationship selectors and join filtering.
- Many-to-many helpers and nested relationship editing.
- Cyclic/self-referencing import remapping.
- Destructive migrations, downgrade, and rollback plans.
- Computed-field execution, hooks, automation, reports, dashboards, and full-text search.
- FastAPI/OpenAPI, native desktop/mobile output, installers, signing, and updates.
- Final commercial license and platform-tested buyer documentation.

## LOCAL VALIDATION STATUS

The final handoff records the exact test and archive counts in `PASS_04A_HARDENING_REPORT.md` and `RELEASE_CHECKLIST.md`.

Ruff and mypy are configured but are not claimed as locally passing unless their results are explicitly recorded. Remote GitHub Actions is not claimed as passing until an actual run is observed.
