# TODO — VERSION 0.3.1

> # DONE: THE CONFIRMED PASS 04 CORRECTNESS AND SECURITY DEFECTS ARE FIXED AND REGRESSION-TESTED.
>
> # NOT FINISHED: EVERY UNCHECKED ITEM BELOW IS REAL. DO NOT MARKET OR DOCUMENT IT AS IMPLEMENTED.
>
> # NEXT: IMPROVE RELATIONSHIP QUERY UX WITHOUT WEAKENING THE HARDENING GUARANTEES.

## DONE — PASS 04A HARDENING

- [x] Add failing regressions for partial multi-upload browser edits.
- [x] Stage and validate all browser uploads before live mutation.
- [x] Apply scalar and attachment metadata changes in one database transaction.
- [x] Compensate promoted files if the operation fails.
- [x] Add restore failure injection across staging and swap phases.
- [x] Preserve or recover the prior database and attachment tree after tested restore failures.
- [x] Add durable interrupted-restore marker recovery.
- [x] Add backup application-definition identity.
- [x] Reject definition mismatch by default.
- [x] Enforce global and field preview settings in HTML and direct endpoints.
- [x] Stream multipart uploads into temporary files with file, request, and file-count limits.
- [x] Stream downloads in chunks.
- [x] Add CSRF tokens, same-origin checks, Host validation, and security headers.
- [x] Require explicit opt-in for non-loopback binding.
- [x] Bump version to 0.3.1.
- [x] Synchronize current-state, continuation, security, attachment, backup, and release documents.

## NEXT — RELATIONSHIP QUERY UX

- [ ] Replace record-by-record relationship label lookup with join-aware read paths.
- [ ] Add searchable and paginated relationship selectors.
- [ ] Add relationship-aware filtering and sorting.
- [ ] Define duplicate-label disambiguation.
- [ ] Add performance tests with realistic related-record volumes.
- [ ] Keep direct foreign-key behavior backward compatible.

## NOT FINISHED — DATA AND PLATFORM ENGINEERING

- [ ] Many-to-many relationship helpers.
- [ ] Cyclic and self-referencing import remapping.
- [ ] Destructive migration plans, previews, backups, and rollback.
- [ ] Computed-field execution.
- [ ] Hooks and automation.
- [ ] Reports, dashboards, and full-text search.
- [ ] Binary import/export bundle outside backup.
- [ ] Legacy attachment migration.
- [ ] Cloud object storage adapters.
- [ ] Malware scanning, thumbnails, conversion, and OCR.
- [ ] Authentication, authorization, sessions, and audit identity.
- [ ] Production WSGI/ASGI or equivalent network layer.
- [ ] FastAPI/OpenAPI generation.
- [ ] Native desktop/mobile targets.
- [ ] Installers, signing, automatic updates, and telemetry policy.

## NOT FINISHED — RELEASE AND COMMERCIAL

- [ ] Observe GitHub Actions on all configured Python versions.
- [ ] Record Ruff and mypy results in a supported development environment.
- [ ] Test Windows, macOS, and Linux beginner flows.
- [ ] Write and review the commercial license.
- [ ] Define generated-application redistribution terms.
- [ ] Define support, refund, privacy, update, and security policies.
- [ ] Produce a platform-tested buyer manual.
