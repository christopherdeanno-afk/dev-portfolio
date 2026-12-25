# Current State — RowFoundry 1.0.3

> **DONE:** a Linux-verified local Python/SQLite CRUD generator, application core, and Gumroad-ready single-developer commercial source release.
>
> **PARTIAL:** relationships are direct foreign keys; selectors remain capped and are not searchable or join-aware.
>
> **NOT FINISHED:** authentication, public deployment, cross-platform buyer validation, and the platform features listed below.
>
> **NEXT:** relationship query usability, after V1 release evidence remains locked.

**Release status:** Gumroad-ready single-developer commercial source release; Linux verified

**Deployment boundary:** one trusted local user with a loopback browser interface

## Done

- Configuration validation, additive SQLite migrations, CRUD, filtering, sorting, pagination primitives, and import/export.
- Direct relationships with database-enforced delete policies and transactional import remapping.
- Managed local attachment storage with metadata, integrity checks, staged promotion, cleanup, backup, and restore.
- All-or-nothing browser record operations across scalar fields and multiple attachments.
- Streamed browser file transfer, preview policy enforcement, CSRF, Host/Origin checks, security headers, and loopback-only default binding.
- Definition-bound backup format v3 and rollback-oriented restore recovery.
- Standalone project generation, isolated wheel installation verification, and exact ZIP manifest/checksum tooling.
- Local validation on Python 3.11: 109 tests, Ruff, strict mypy, truth audit, working-core verification, and isolated-install verification all pass.

## Partial

- SQLite and the filesystem do not share one native transaction; RowFoundry uses staging, compensation, durable markers, and recovery.
- Relationship read paths currently perform per-record display lookup; selectors are capped and unpaginated.
- Browser limits are fixed development-server caps, not production quotas.
- MIME policy is not malware scanning or forensic file validation.
- Browser request protections do not create user identity, authentication, or authorization.

## Not finished

- Searchable/paginated relationship selectors, join-aware reads, and many-to-many helpers.
- Destructive migrations, computed fields, hooks, automation, reports, and full-text search.
- Cloud storage, malware scanning, thumbnails, image conversion, OCR, API generation, desktop/mobile output, installers, signing, and automatic updates.
- Authentication, authorization, sessions, audit identity, and production network serving.
- Windows and macOS buyer-flow validation and platform-specific onboarding.

## Next

Keep the V1 attachment, restore, browser-security, packaging, Ruff, and mypy gates intact. Build relationship query usability as one measured vertical slice with compatibility and query-count tests.
