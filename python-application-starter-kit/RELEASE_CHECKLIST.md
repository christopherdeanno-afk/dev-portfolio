# RELEASE CHECKLIST — VERSION 0.3.1

> # DONE: SOURCE, TEST, WHEEL, AND ARCHIVE GATES FOR THE IMPLEMENTED LOCAL CORE ARE RECORDED BELOW.
>
> # NOT FINISHED: REMOTE CI OBSERVATION, STATIC-ANALYSIS RESULTS, PLATFORM TESTING, AUTHENTICATION, FINAL LICENSE, AND BUYER DOCUMENTATION REMAIN RELEASE BLOCKERS.
>
> # NEXT: DO NOT PROMOTE THIS AS A PRODUCTION NETWORK PLATFORM.

## VERSION AND TRUTH

- [x] `pyproject.toml` version is 0.3.1.
- [x] package `__version__` is 0.3.1.
- [x] browser server version is 0.3.1.
- [x] generated-project metadata is 0.3.1.
- [x] primary handoff documents identify version 0.3.1.
- [x] `PASS_04A_HARDENING_REPORT.md` exists.
- [x] truth audit checks the hardening markers and loud documentation sections.

## FUNCTIONAL CORE

- [x] Configuration, SQLite, CRUD, and additive migrations.
- [x] Direct enforced relationships and safe relationship import.
- [x] Browser and CLI attachment workflows.
- [x] All-or-nothing multi-upload browser edits.
- [x] Streamed upload and download paths.
- [x] Global and field preview enforcement.
- [x] CSRF, Origin, Host, and loopback-default controls.
- [x] Backup format v3 definition identity.
- [x] Staged, rollback-safe restore and interrupted-restore recovery.
- [x] Standalone generated projects.

## LOCAL VALIDATION

- [x] Source compilation passes.
- [x] Focused Pass 04A failure/security tests pass.
- [x] Full automated suite passes.
- [x] Project-truth audit passes.
- [x] Working-core verification passes.
- [x] Wheel builds.
- [x] Clean virtual-environment installation passes.
- [x] Installed CLI smoke checks pass.
- [x] Exact release ZIP has no duplicate or unsafe paths.
- [x] Exact release manifest matches archive members.
- [x] SHA-256 checksum matches.
- [x] Exact produced archive is freshly extracted and reverified.

Exact counts and checksum: see `PASS_04A_HARDENING_REPORT.md`.

## SECURITY BOUNDARY

- [x] Browser defaults to loopback.
- [x] Remote binding requires explicit `--allow-remote`.
- [x] Documentation warns that remote mode has no authentication or permissions.
- [x] State-changing browser requests require CSRF and same-origin context.
- [x] Security headers are emitted.
- [ ] Authentication and authorization.
- [ ] Production network deployment guidance.
- [ ] Malware scanning and deep content inspection.
- [ ] Formal security review.

## NOT FINISHED — RELEASE BLOCKERS

- [ ] Observe remote GitHub Actions for all configured Python versions.
- [ ] Run and record Ruff and mypy in an environment where they are installed.
- [ ] Test supported beginner flows on Windows, macOS, and Linux.
- [ ] Finalize commercial license and redistribution rights.
- [ ] Finalize support, refund, privacy, updates, and security policies.
- [ ] Produce and test the buyer-facing manual.
- [ ] Decide whether the product is sold as source, generator, template, or supported platform.
