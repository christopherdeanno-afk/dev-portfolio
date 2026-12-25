# Unresolved Decisions

Pass 3 classifies unresolved decisions by the implementation phase that actually needs evidence. None currently blocks beginning the Phase 1 Rust/headless foundation.

## Resolve during Phase 1 before first verified native build
1. Exact pinned Rust toolchain version.
2. Concrete Cargo dependency versions actually required by the headless spine.
3. Concrete Rust error/result types at the first executable/runtime boundary.

## Resolve before Phase 2 persistence/determinism verification
4. Exact structured serialization crate/encoding.
5. Exact physical save package form (single file vs transactional directory/container); logical atomicity contract is already fixed.
6. Exact checksum/integrity implementation details.
7. Compression codec/levels by artifact class where compression is actually useful.

## Resolve before expanded graphical/platform work
8. Final internal render target resolution/aspect policy beyond the temporary
   Pass 8 320x180 test room.
9. Final atlas page size; prior planning candidates remain non-authoritative until
   hardware/art evidence exists.
10. SDL3 wrapper upgrade/replacement policy if upstream migration status, project
    needs, or platform evidence warrants a different narrow binding boundary.

## Resolve before deep dungeon/streaming verification
11. Extreme-floor chunk dimensions, streaming radius and active-entity budgets.
12. Whether first dungeon entry freezes generator/content versions for all future floors or future uninstantiated floors may adopt explicitly compatible newer versions. Each committed floor must record its actual lineage either way.

## Resolve before persisting or replaying the local-loop state
13. Whether the current `LocalGameState` becomes a component of an expanded
   `RuntimeCore` authoritative state, or a separate versioned gameplay session
   owns fixed-step integration. The decision must update state-hash/replay/save
   schemas together; no accidental serialization of the Pass 14
   collision/sentry/restart fixtures, their session-local actor IDs, or their
   temporary semantic tile grid.

## Resolve before progression/balance verification
14. Final player-power weights.
15. Final damping coefficient, clamps and saturation; 0.30-0.45 remains only a simulation search range.
16. Final encounter/resource/hazard budget coefficients.

## Resolve before player-build content/runtime verification
17. Final small primary-attribute vocabulary, formulas, diminishing-return
   policy, and exact resource model; no conventional mana model is assumed.
18. Exact active-loadout/input budget, casting interruption/recovery policy,
   and passive-selection UX after input/UI/playtest evidence exists.
19. Final authored origin-archetype names, starting packages, training routes,
   and initial proficiency biases; the classless/soft-origin rule is accepted,
   but names/content are not.
20. Magic gameplay disciplines/resource costs may be schema-ready before lore,
   but the metaphysical source of mortal magic and its relation to the gods,
   Sundering, and Wounds remain authorial unresolved questions.
21. Exact advancement currency, global-level policy, mastery award policy,
   retraining cost/institution, and ordinary-death/checkpoint interaction.
22. Versioned player-build save/replay/state-hash DTO, ability supersession/
   migration policy, and the exact boundary between permanent knowledge and
   temporary equipment/relic grants.

## Resolve before authoritative economy features ship
23. Exact Steam inventory/market/store mapping.
24. Exact backend hosting/database provider.
25. Trusted issuance/verification design for any procedurally generated gameplay loot intended to become externally tradable. Editable local save state cannot be the minting authority.

Deferred does not mean locally arbitrary. The owning implementation pass must resolve each decision through evidence and reconcile current truth before claiming the affected capability verified.
