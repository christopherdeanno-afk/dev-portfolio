# Roadmap

## Current milestone — Documentation foundation
Convert the bootstrap scaffold from generic placeholders into a navigable product specification before product code: define the game, major ownership, placement rules, contracts, dependencies, validation expectations, unresolved decisions, and implementation order.

## Milestone 1 — Native headless foundation
Reproducible Rust build produces a native headless executable with timing/state/shutdown/logging/test evidence.

## Milestone 2 — Deterministic persistence foundation
Stable IDs, RNG streams, serialization versions, basic save integrity, replay/state hashes, and compatibility contracts work under tests.

## Milestone 3 — First visible room
A window displays a tile map and animated player sprite with camera/input/collision and deterministic state.

## Milestone 4 — First combat slice
Enemy lifecycle, combat, damage, pickups, inventory, simple UI, audio, and save/load work together.

## Milestone 5 — First generated floor
A dungeon floor is generated, validated, played, persisted, reloaded, and reproduced correctly.

## Milestone 6 — First generated region/town
A save owns a generated region and town with persistent NPC identities, shops/services, secrets, and world links.

## Milestone 7 — First procedural story chain
Structured world truth produces consistent NPC knowledge, rumors, quests, and persistent outcomes without runtime AI.

## Milestone 8 — Cross-dungeon progression
Multiple dungeons demonstrate damped entry scaling, frozen instantiated context, meaningful grinding/replay rewards, and deeper reach after progression.

## Milestone 9 — Content scale campaign
Large validated libraries create visual/gameplay/narrative variety under automated stress testing.

## Milestone 10 — Steam-ready offline game
Controller/input, achievements, cloud saves, packaging, accessibility/localization, performance, recovery, release pipeline, and Steam Deck validation meet gates.

## Milestone 11 — Optional authoritative economy
Only after the local game is stable: trusted item identity, ownership, trade/store/market functionality, security/fraud controls, reconciliation, and audit.

## Milestone 12 — Full content and launch hardening
Expand toward the complete 25-region/25-town/25-dungeon target, simulate long-tail floors through 500, finalize content/assets/audio, certify updates/migrations, and close release blockers.
