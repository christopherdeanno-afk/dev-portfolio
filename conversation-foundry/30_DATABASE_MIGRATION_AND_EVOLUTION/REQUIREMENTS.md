# Database Migration and Evolution Requirements

- Migration must be deterministic and transactional for the declared bounded path.
- Additive schema creation must preserve existing accepted data.
- Legacy duplicate consolidation is allowed only when the retained raw records prove exact equivalence.
- Differing legacy records under one stable identity must fail closed and remain intact.
- Preserve import-observation provenance during consolidation.
- Do not describe this bounded backfill as a mature public migration framework.
- Future schema versions require explicit version registry, forward/rollback plans, recovery snapshots, and package upgrade evidence.
