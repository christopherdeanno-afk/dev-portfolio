# Implementation Order

## Phase 0 — documentation and contracts
1. Product/design/technical documentation. **DONE — Pass 1.**
2. Major ownership/current-truth activation. **DONE — Pass 1.**
3. Implementation-contract hardening: package layout, dependency direction, timing, coordinates, IDs, determinism, persistence, content/asset standards, errors and test gates. **DONE — Pass 2.**
4. Adversarial pre-implementation readiness audit: trace end-to-end transactions, version/identity boundaries, failure paths, test ownership and unresolved decisions. **DONE — Pass 3.**
5. Explicitly defer phase-local decisions that need real implementation/art/benchmarks.

## Phase 1 — Rust workspace and headless spine
Create only the planned files required by the accepted single-package layout:
- root Cargo/toolchain/lock files;
- `src/lib.rs`;
- `src/main.rs`;
- `src/app/headless_main.rs`;
- minimal app/runtime module files under existing owners.

Acceptance:
- pinned toolchain;
- `cargo build --locked`;
- `cargo test --locked`;
- headless executable runs without SDL/window/audio/network;
- exact requested 60 Hz logical tick count;
- repeated identical run produces identical state hash;
- clean shutdown/error codes;
- no gameplay claim beyond evidence.

## Phase 2 — deterministic foundations
Stable IDs/hashing; xoshiro256++ v1 vectors; typed RNG substreams; generation versions; deterministic ordering; serialization primitives; save manifest/atomic write/checksum/backups; replay/state-hash foundation.

## Phase 3 — platform/presentation foundations
Platform abstraction; SDL3 window/input/audio-device seams; tile/sprite renderer, camera/layers/text/UI primitives; audio mixer and semantic input layer. Headless remains first-class.

## Phase 4 — first playable local loop
**Passes 10–17 establish a verified foundation:** fixed-point player movement,
a code-owned local collision fixture, tick-aligned semantic held/pressed input,
read-only snapshots, bounded health/basic melee/contact damage, typed combat
geometry, one code-owned solid sentry fixture, and native SDL local-loop
composition. Pass 13 also adds a temporary local `Playing`/`Defeated` phase,
frozen defeated gameplay, and press-edge-only fixture reset. The remaining work
is real player-death/checkpoint consequences, content-driven actor archetypes/
spawning/AI, item pickup/inventory/equipment, and minimal world/town/dungeon
transitions. Pass 14 adds only bounded local actor identity/lifecycle and an
ordered snapshot collection. Pass 15 adds only a shared semantic floor/wall
room grid, intentionally not a general ECS, tileset, asset, or content runtime.
Pass 16 adds only temporary shape-only health/defeat feedback from that existing
read-only snapshot, intentionally not a final UI, text, asset, localization, or
checkpoint/death-consequence system.
Pass 17 adds only the temporary canonical Xbox-style local controller profile:
D-pad/left stick movement, south/east/Start actions, fixed hysteresis, and
disconnect release beneath device-free semantic input. It is not player
assignment, persistent remapping, configurable controller policy, rumble,
Steam Input, or certification support.

Before broad player-build runtime work, complete the documented player-build
content-contract sequence: classless core/soft origins, stable ability and
discipline IDs, known-versus-readied state, prerequisite grammar, typed effect
families, mastery/progression inputs, equipment modifier hooks, validators, and
save compatibility. See `src/game/player/BUILD_ARCHITECTURE.md`. This planning
direction is not evidence that any build, magic, item, or progression runtime
exists.

## Phase 5 — content and asset pipeline
Schemas, stable content IDs, registries, source-to-runtime bundles, sprite/animation/tile/audio pipeline, preview/inspection tools, duplicate/balance/compatibility checks, small validated starter libraries.

## Phase 6 — world/town generation
Master seed/streams, overworld regions/biomes/connectivity/landmarks, towns/buildings/services/populations, persistence and validation.

## Phase 7 — dungeon generation
Dungeon identity/first-entry context; floor dimensions; topology/rooms/corridors/doors/locks/keys; hazards/encounters/loot/traps/puzzles/secrets/boss spaces; validators/repair/fallback; lazy generation/persistence.

## Phase 8 — progression/deep difficulty
Player-power model, damped untouched-dungeon adaptation, frozen instantiated context, revisit/grinding/replay rewards, floor difficulty bands, large-scale/nightmare simulation.

## Phase 9 — NPC/narrative/quest
Structured world truth/history, persistent NPC identity/relationships/knowledge/schedules, factions/conflicts/rumors/lore, quest/dialogue generation, consistency validation and persistence.

## Phase 10 — content expansion
Populate and validate large sprite/NPC/enemy/boss/item/room/secret/trap/puzzle/story/quest/audio/event/world/town/dungeon-theme libraries. AI may author drafts; only validated content ships.

## Phase 11 — Steam/platform/optional economy
Steam adapter/achievements/input/cloud/Deck; authoritative inventory/ownership; optional trade/market/store/limited runs; security/fraud/reconciliation/audit.

## Phase 12 — release hardening
Save migration/recovery, soak/performance/memory, localization/accessibility, packaging/CI/release gates, crash/support tooling, content hotfix pipeline, security/platform validation, release evidence.

No phase is complete from file/code presence alone. Implemented, tested, verified, supported and released are separate states.
