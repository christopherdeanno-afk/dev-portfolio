# Architecture Overview

The project is a custom native 2D action-adventure runtime and game written in Rust. It intentionally avoids a general-purpose game engine. Thin low-level libraries may provide OS, window, input, audio, graphics, compression, networking, font, or file-format services, but project-owned code defines gameplay, rendering policy, procedural generation, persistence, content semantics, progression, and validation.

## Major layers
1. **Platform boundary** — OS/hardware services behind project-owned interfaces.
2. **Core runtime** — lifecycle, main loop, timing, state transitions, resource ownership, diagnostics.
3. **Presentation** — rendering, sprites, tilemaps, animation, camera, UI, audio, effects.
4. **Game simulation** — player, entities, collision, combat, interactions, enemies, bosses, towns, dungeons.
5. **Procedural systems** — deterministic world/town/NPC/story/dungeon/item/loot/trap/secret generation plus validation and repair.
6. **Persistence** — versioned saves, generated-content manifests/snapshots/deltas, migrations, recovery, cloud conflict handling.
7. **Content vocabulary** — shipped structured libraries and art/audio assets used by deterministic generators. No runtime generative AI is required.
8. **Optional authoritative services** — identity, inventory authority, trading, marketplace, developer store, fraud/audit. Core single-player remains offline-capable.
9. **Development-only systems** — Python tooling, authoring, simulation, validation, benchmarking, packaging, audit, CI, evidence.

## Architectural rule
Dependencies should point inward toward stable contracts. Platform-specific, Steam-specific, economy-specific, and tooling-specific details must not leak into unrelated gameplay logic. Generated persistent content must retain enough version and identity data that updates do not silently rewrite a player's existing world.
