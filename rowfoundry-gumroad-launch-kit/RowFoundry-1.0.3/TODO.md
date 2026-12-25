# TODO — RowFoundry 1.0.3

> **DONE:** V1 establishes a Python 3.11-compatible, locally verified RowFoundry core with required lint and strict type checks.
>
> **NOT FINISHED:** this roadmap is product work, not V1 release scope.
>
> **NEXT:** relationship query usability.

## V1 complete

- [x] Preserve the inherited source as the `legacy-v0.3.1-pass04a` Git tag.
- [x] Repair Python 3.11 compatibility and run the complete suite under Python 3.11.
- [x] Rename distribution, import package, commands, generated runtime, release ZIP, and browser identity to RowFoundry.
- [x] Make Ruff and strict mypy required CI checks.
- [x] Validate source, wheel installation, release archive structure, and fresh extraction locally.

## Next engineering slice

- [ ] Join-aware relationship display reads without N+1 queries.
- [ ] Searchable, paginated relationship selectors with duplicate-label disambiguation.
- [ ] Relationship-aware filtering and sorting.
- [ ] Query-count and realistic-volume performance tests.
- [ ] Preserve direct foreign-key configuration compatibility.

## Deferred product work

- [ ] Many-to-many helpers, cyclic import remapping, and destructive migrations.
- [ ] Authentication, authorization, production hosting, cloud storage, malware scanning, and content processing.
- [ ] API/native targets, installers, signing, updates, reports, automation, and full-text search.

## Commercial follow-through

- [x] Single-developer buyer license, End Product redistribution rights, refund, privacy, support, and update terms.
- [x] Storefront positioning as a local CRUD source generator.
- [ ] Windows and macOS buyer-flow validation.
- [ ] Gather buyer feedback, support patterns, and refund reasons before changing the $9.99 launch price.
