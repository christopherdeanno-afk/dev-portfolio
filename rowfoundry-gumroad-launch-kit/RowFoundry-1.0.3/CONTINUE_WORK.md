# Continue Work — after RowFoundry 1.0.3

> **DONE:** V1 closes the known Python compatibility and local static-analysis gaps while preserving the hardened application core.
>
> **NOT FINISHED:** relationship query usability and all non-local-platform features.
>
> **NEXT:** one relationship-query vertical slice; do not open several feature tracks together.

## Non-negotiable release guarantees

- A failed browser write must not silently retain earlier changes from that request.
- Validate and stage all uploads before live mutation; compensate file promotion failures.
- Do not replace live restore state before incoming database and binaries validate.
- Keep durable recovery state until the replacement is verified.
- Enforce preview policy both in rendered HTML and the direct endpoint.
- Stream browser file transfer and keep loopback binding as the default.
- Do not describe CSRF, Origin, or Host checks as authentication.
- Keep Python 3.11 compilation, 109 tests, Ruff, strict mypy, truth audit, installation verification, and release-archive verification green.

## Recommended next slice

1. Add a join-aware relationship display read API.
2. Define stable duplicate-label disambiguation.
3. Add paginated selector search and relationship filters.
4. Add query-count and realistic-volume performance tests.
5. Preserve existing direct foreign-key configuration behavior.
6. Update the current-state, release notes, tests, and release evidence in the same change.
