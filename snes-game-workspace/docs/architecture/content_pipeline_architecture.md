# Content Pipeline Architecture

The game ships a large curated/pre-generated vocabulary of sprites, tiles, animations, palettes, audio, NPC components, enemies/bosses, story/quest fragments, room/puzzle/trap/secret patterns, items/affixes, loot, difficulty profiles and world/town components.

## Pipeline
```text
source content/assets
 -> schema + provenance/license validation
 -> stable canonical IDs + cross-reference validation
 -> duplicate/balance/solvability checks where applicable
 -> asset normalization / atlas-bank build
 -> deterministic runtime bundle compile
 -> manifest + bundle hashes + content-library version
 -> shipping package
```

Content IDs are independent of filenames/display names. Runtime compact keys require collision checking.

Runtime data cannot contain arbitrary executable scripts. Collections used for deterministic selection are canonically ordered.

Post-release content may expand future/uninstantiated generation without rerolling committed artifacts.

Development-time AI may author drafts, but the same validation/promotion gates apply.

Future third-party packs are raw source/reference inputs with provenance; classify/normalize/approve them and ship only processed assets actually used.
