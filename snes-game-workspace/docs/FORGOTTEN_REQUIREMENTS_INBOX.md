# Forgotten Requirements Inbox

Use this only for requirements discovered before a clear semantic owner is confirmed. Route each entry to an existing owner or topology change control; this is not a permanent implementation bucket.

## Pass 3 adversarial readiness review
The following potential gaps were discovered and routed to existing owners; no new architectural folder was required:

- New-game creation must be transactional and must not expose a loadable partial save. Routed to `src/game/states/new_game` + save owners.
- Load/migration/recovery must complete before a session becomes authoritative. Routed to `src/game/states/load_game` + save/recovery owners.
- Dungeon first-entry context must freeze once and not chase later player power. Routed to `src/dungeon/entry_context` + difficulty/progression owners.
- A newly generated floor must validate/repair and persist successfully before gameplay activation. Routed to `src/dungeon/floor_loading`, `src/dungeon/persistence`, `src/save/generated_content`.
- Local gameplay item identity must remain distinct from authoritative economy identity. Routed to items/inventory/save/economy owners.
- Local procedural loot cannot become tradable merely because a save says it is. Routed to authoritative grants/ownership and future Phase 11 issuance design.
- Future uninstantiated content after an update requires explicit compatibility/version selection and lineage recording. Routed to `src/content_updates/compatibility` and generated-content persistence.
- Third-party source-pack filenames must not become stable persistent runtime IDs. Routed to `tools/asset_pipeline` + `assets`.
- Headless determinism needs a canonical/versioned authoritative state-hash projection independent of logging/presentation/cache state. Routed to `src/replay/state_hashes`.
- Shutdown must quiesce authoritative mutation before final persistence/resource teardown. Routed to lifecycle/shutdown owners.

## Unowned findings
**None.** The master scaffold has an appropriate existing owner for every gap found in Pass 3.
