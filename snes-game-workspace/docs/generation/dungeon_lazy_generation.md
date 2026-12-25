# Dungeon Lazy Generation

## First entry
1. Resolve dungeon identity/profile.
2. Capture the progression snapshot required by entry scaling.
3. Calculate and **freeze** dungeon entry difficulty context.
4. Derive dungeon seed/substream root.
5. Generate Floor 1 candidate only.
6. Validate reachability/solvability/fairness/budgets.
7. Deterministically repair or bounded-regenerate if needed.
8. Commit floor + generation manifest.
9. Enter the committed floor.

Floor N is generated only when first reached. Its request identity includes dungeon identity, floor number, frozen entry context and applicable generation/content/schema versions.

A candidate is not world truth until validation succeeds and persistent/runtime commit completes. A crash during candidate construction may discard it and regenerate identically from stable inputs.

Existing committed floors are never implicitly replaced by the current generator after an update.
