# Content Registry

Shipped deterministic generators draw from versioned structured libraries under `content/` and asset libraries under `assets/`.

Primary structured vocabularies:
- `content/world` — global profiles plus 25 region/town/dungeon slots.
- `content/npcs` — names, traits, roles, histories, relationships, knowledge, schedules, dialogue/rumor/service components and visual references.
- `content/narrative` — histories, motifs, arcs, factions, conflicts, quest/dialogue/rumor/lore patterns, causal/consistency rules.
- `content/enemies`, `bosses`, `minibosses` — combat archetypes/behaviors/modifiers/rewards.
- `content/items`, `loot` — item vocabulary, affixes/behaviors/rarity/power and reward tables.
- `content/secrets`, `traps`, `puzzles` — exploration challenge vocabularies and fairness rules.
- `content/difficulty` — progression/scaling/floor-band/fairness profiles.
- `content/shops` — NPC shop behavior data.
- `content/events`, `developer_store` — seasonal/promotional/limited/developer catalog data.
- `content/templates` — canonical schemas/examples for generated content kinds.
- `content/cutscenes`, `tutorial`, `achievements` — presentation/progression support content.

Visual/audio vocabulary lives under `assets/source/`, especially the extensive `assets/source/sprites/` taxonomy. Processed runtime forms live under `assets/processed/`.

Development-time AI may populate these libraries, but shipped entries must pass schemas, references, balance/compatibility checks, generation simulation, and relevant fairness/solvability validation.
