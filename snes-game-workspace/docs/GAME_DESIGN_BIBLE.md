# Game Design Bible — Current Design Authority

## Core game
Top-down 2D action-adventure with a late-16-bit / SNES-plus presentation: tile-based environments, pixel sprites, real-time combat, inventory/equipment, towns, NPCs, quests, secrets, bosses, and dungeon exploration. The visual target is only modestly more elaborate than a polished late-SNES action-adventure; complexity should come primarily from systems and procedural variety.

## Gameplay identity — Zelda Plus / Diablo Minus
The game deliberately occupies the middle note between a classic top-down action-adventure and a loot-driven dungeon crawler: **Zelda Plus / Diablo Minus**. Zelda-like clarity leads—readable sprites, deliberate movement, responsive real-time combat, exploration, towns, NPCs, landmarks, environmental interaction, secrets, clues, keys, doors, puzzles, traps, and memorable dungeon spaces. Diablo-like depth extends that foundation through meaningful equipment and build growth, permanent upgrades, rarity and rare rewards, elite encounters, replayable procedural dungeons, repeated runs, and long-term progression.

The world must remain important: it is not a menu attached to an endless combat arena. Regional identities, towns, local stories, NPC relationships, rumors, travel, dungeon entrances, world history, and environmental clues should make exploration matter.

Dungeons are the principal long-term progression engine. They combine exploration, locks/keys, environmental interactions, secrets, traps, puzzles, and memorable spaces with procedural generation, loot progression, repeated runs, elite encounters, increasing difficulty, build progression, and rare rewards.

Combat depth must never make ordinary play visually or mechanically unreadable. Enemies, projectiles, status effects, hazards, groups, elites, and deep-floor pressure are welcome when a player can understand what hit them, what an enemy is doing, where danger lies, and what safe route or response remains. Deep difficulty should arise from mechanics, encounter composition, arenas, hazards, and decisions—not screen-filling swarms, click-spam, particle clutter, stat overload, or arbitrary inflation.

**Design check:** when a future mechanic is uncertain, ask, “Does this still feel like Zelda Plus / Diablo Minus?” Pull features toward Zelda when they create chaotic ARPG combat, unreadable clutter, excessive stat complexity, or grinding without exploration. Push toward Diablo when progression, loot, replayability, or character growth becomes too shallow. The target remains the middle note.

## World structure
- 25 major world regions.
- Approximately 25 associated towns.
- 25 associated major dungeons.
- Overworld roads, paths, wilderness, landmarks, secrets, biome/theme variation, travel connections, and dungeon entrances.
- Towns contain generated layouts, buildings, services, shops, NPC populations, relationships, rumors, local histories/conflicts, quests, secrets, and links to nearby dungeons.
- A new save owns its generated world identity.
- Initial implementation may activate only about four region/town/dungeon chains while retaining full-scale architecture.

## New-game generation
A new game creates a master seed and deterministic substreams. The generator may establish overworld structure, region placement, town identities/layouts, NPC populations and relationships, factions/conflicts, world-history facts, story hooks, quests, rumors, shops, secrets, dungeon identities/themes, and generation profiles. Dungeon floors are generated lazily when first entered rather than pre-building all 12,500 possible floors.

## Opening prologue — The Sundering of War
The canonical authored opening is
`content/cutscenes/templates/valdoth_sundering_prologue.md` with stable ID
`cutscene.valdoth_sundering_prologue.v1`. On a new player start, the future UI
presents it as scrollable text; players may skip it and later read it again in a
lore journal. The prologue establishes Aelyra (Life), Varkhul (War), and Nhalor
(Death); Varkhul's twenty-five remains/wounds; the twenty-five great dungeons and
their five hundred Descents; Death's corruption; and the protagonist's exceptional
return from death. Its authored text is not yet a validated runtime bundle or a
working New Game sequence.

## Dungeon depth and dimensions
Each major dungeon supports up to 500 floors. Normal UI displays the current floor without exposing an `x / 500` maximum so the dungeon feels effectively endless.

Floor dimensions start at 80 x 80 and grow by five tiles on alternating axes: 80x80, 85x80, 85x85, 90x85, 90x90, 95x90, and so on.

```text
width  = 80 + 5 * ceil((floor - 1) / 2)
height = 80 + 5 * floor((floor - 1) / 2)
```

Large floors require chunk-aware runtime/generation/storage design rather than a naive assumption that every extreme-floor tile/entity is always active in memory.

## Lazy generation and persistence
On first dungeon entry, derive the deterministic dungeon identity and freeze a dungeon-entry difficulty context. On first entry to a floor, generate, validate, repair/regenerate as needed, and persist that floor identity/state.

Once persistent gameplay content has been generated for a save, ordinary updates must not silently replace it. Saves retain enough seed, version, component identity, manifest, delta, and/or snapshot information to preserve historical generated state.

## Difficulty and progression
Do not fully level-scale against the player. Untouched dungeons may adapt only partially to overall progression. A large player-power increase should produce a smaller future-dungeon difficulty increase so the player keeps a meaningful advantage. Once a dungeon is instantiated, it does not continually chase later player power.

Difficulty bands:
- Floors 1–50: medium baseline / learning and growth.
- Floors 51–100: strong ramp.
- Floors 101–300: serious endgame/mastery.
- Floors 301–449: extreme mastery.
- Floors 450–500: deliberately brutal post-endgame nightmare territory.

Difficulty comes from encounter composition, attack-pattern interaction, arena geometry, traps/hazards, elite modifiers, resource/navigation pressure, boss complexity, and reduced safe space—not mainly arbitrary HP/damage inflation. Unavoidable instant death, impossible key/lock dependency, disconnected required content, impossible puzzles, unavailable mandatory items, or unsignaled unavoidable hazards are generator defects.

## Grinding and revisiting
Completed floors may be revisited for ordinary resources, normal drops, missed secrets, build improvement, practice, and ultra-rare replay rewards. A conceptual initial jackpot target is around one successful floor replay in 1,000, rolled once per legitimate completed replay rather than per enemy; final numbers remain tunable. A dedicated deterministic reward stream should resist trivial save/reload reroll abuse.

## Player-power model
The hidden progression estimate may consider offense, defense, health, mobility, abilities, equipment, weapons, permanent upgrades, rare rewards, dungeon records, bosses defeated, secrets found, milestones, and build synergy. It supports damped new-content tuning and simulations; it must never simply make enemies match current player stats.

## NPC and narrative generation
No runtime AI model is required. NPCs are generated from shipped compatible vocabularies for names, visuals, occupations, traits, histories, relationships, knowledge, beliefs, goals, fears, preferences, schedules, dialogue structures, rumors, services, quest hooks, dungeon links, secrets known, and reaction state. Generated identity and relationships persist.

Narrative generation begins with structured world truth: who did what to whom, where, when, why, and consequences. Lore, rumors, quests, NPC knowledge, dialogue structures, intentional misinformation, and dungeon/town story hooks derive from shared truth. Accidental contradictions fail consistency validation.

## Combat, enemies, bosses, traps, puzzles, secrets
Combat is real-time, readable, responsive, and suited to top-down sprite/tile play. Enemies/bosses combine bounded archetypes, behaviors, attacks, defenses, phases, modifiers, arena requirements, biome affinities, and drops.

Traps and puzzles require telegraphing, solvability, validation, and fair dependency rules.

Secrets are a major pillar: suspicious/breakable/bombable structures, hidden switches, environmental patterns, push-block arrangements, sequences, item gates, sound/visual clues, NPC hints, false dead ends, secret rooms, multi-room/floor mysteries, town secrets, overworld secrets, and dungeon secrets. **Hard to notice is good; impossible to infer is bad.**

## Items and loot
Item definition and item instance are separate. Procedural instances can use archetype, material/profile, rarity, power budget, primary/secondary properties, special behavior, visual identity, naming/description components, origin, and provenance. Loot should be depth/context appropriate without perfectly mirroring current player power; exceptional lucky finds are allowed.

## Shipped content libraries
The release contains the generator vocabulary: NPC, narrative, enemy, boss, miniboss, item, loot, trap, secret, puzzle, room/dungeon, town, world, shop, event, sprite, tile, animation, palette, audio, UI, and rule/validator libraries. Development-time AI may help create/audit structured drafts, but promotion requires schemas, registries, reference checks, deduplication/similarity checks where useful, balance simulation, compatibility, fairness/solvability, stress generation, and repair/rejection gates.

## Content updates
Post-release packs may add new generator vocabulary. Already-instantiated persistent content remains stable. New saves and eligible not-yet-generated content may use newer content versions. Generated records retain generator/content/schema versions, seed/stream identity, selected component IDs, and persistent state sufficient for compatibility.

## Economy and developer items
Local-only/bound gameplay items may be local. Anything transferable or externally valuable requires authoritative identity/provenance and cannot be minted by editing a local save. Architecture anticipates player trading, marketplace listings, Steam integration where suitable, developer storefront, seasonal/event items, promotions, limited runs, serial numbers, purchase limits, receipts, ownership history, anti-duplication/forgery, reconciliation, revocation/rollback, and audit.

A powerful developer/premium item may slightly influence future ungenerated dungeon difficulty, but the response remains damped so the item retains real power. Previously instantiated content remains unchanged.

## Offline boundary
Ordinary single-player gameplay remains playable offline. Network is required only for capabilities that genuinely need authoritative remote state, such as economic transfers, marketplace operations, purchases, authoritative inventory sync, or selected platform services.

## Accessibility/localization/input
Controller and keyboard are first-class. Remapping, readable UI, text controls, contrast/flash/shake options, audio/visual cue alternatives, reasonable assists, localization-safe layout, and font fallback are system requirements rather than release-week patches.

## Tunable rather than fixed
Exact drop rates, power weights, scaling coefficients, enemy stats, economic pricing, room counts, library counts, and asset-volume targets remain tunable until simulations/playtests produce evidence.
