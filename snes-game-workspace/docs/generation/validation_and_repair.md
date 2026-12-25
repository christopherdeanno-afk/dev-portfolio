# Validation and Repair

Generation is a transaction:

```text
candidate -> validate -> deterministic repair/regeneration -> commit
```

## Required validator classes
- structural/schema/bounds validity;
- entrance/exit reachability;
- required progression connectivity;
- lock/key dependency ordering;
- puzzle solvability and prerequisite availability;
- secret clue/prerequisite validity where intended to be inferable;
- boss/miniboss arena feasibility;
- encounter/hazard combined budget;
- no unavoidable instant-death entry state;
- content-reference validity;
- memory/size limits;
- deterministic state hash.

## Repair hierarchy
1. local deterministic repair;
2. deterministic invalid-subcomponent replacement using a dedicated repair key/stream;
3. bounded full candidate regeneration using a stable attempt index;
4. deterministic safe fallback template/profile.

Unbounded `while invalid: reroll` loops are forbidden.

Large seed campaigns record validator failure, repair and fallback rates.
