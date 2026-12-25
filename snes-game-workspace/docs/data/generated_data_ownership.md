# Generated Data Ownership

Generation owns candidate construction only. Once a candidate is validated and committed, ownership transfers to persistent world/runtime state.

Consequences:
- generator updates do not mutate previously committed artifacts in place;
- runtime systems mutate only permitted persistent deltas/state through gameplay;
- save owns durable representation, not gameplay semantics;
- preview output is not automatically promoted;
- artifact IDs/manifests remain stable references for diagnostics/replay/migration.
