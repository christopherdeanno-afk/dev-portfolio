# Product Vision

## Finished product
Build a commercial-quality, native, top-down 2D action-adventure with a late-16-bit / SNES-plus visual language, a procedurally generated persistent world, deep long-tail dungeon progression, and enough curated content vocabulary that separate saves can feel meaningfully different without any runtime generative-AI dependency.

The intended experience is not an MVP, tech demo, roguelike prototype, or generic reusable engine. The destination is a finished game whose runtime is specialized for this one family of gameplay.

## Player-facing pillars
1. **Immediate readable action-adventure play.** Movement, combat, items, secrets, towns, NPCs, exploration, and dungeons must feel understandable in the tradition of polished 16-bit action-adventure games.
2. **A world that belongs to the save.** A new game creates a deterministic world identity. Towns, NPCs, relationships, story truth, dungeon identities, and lazily generated dungeon floors persist once instantiated.
3. **Meaningful power growth.** Players keep what they earn. New untouched dungeons may adapt partially, but scaling must never cancel progression. Returning to older instantiated content should visibly demonstrate increased power.
4. **Deep dungeons that feel effectively endless.** Each major dungeon can support 500 floors. The UI does not advertise the cap. Very deep floors become extreme mastery content rather than ordinary campaign expectations.
5. **Lots of fair secrets.** Secrets should reward observation, experimentation, memory, item use, world knowledge, and inference. Hard to notice is acceptable; impossible to infer is not.
6. **High replay variety without runtime AI.** The released game ships a large curated library of compatible components, rules, schemas, art, audio, and content data. Deterministic generators assemble and validate those components.
7. **Offline-first single-player.** Ordinary play must remain functional without a network. Remote authority is introduced only for capabilities that genuinely need it, especially economically valuable transferable items.
8. **Expandable after release.** New content packs may enlarge the generator vocabulary while already-generated persistent content remains stable under the compatibility contract.

## World scale
The architecture targets 25 major regions, approximately 25 associated towns, and 25 associated major dungeons arranged across an overworld with roughly the practical traversal scale and density target of a large classic 16-bit action-adventure world. The initial playable implementation may expose only a subset; the architecture is not allowed to assume the subset is the final product.

## Commercial and platform intent
The project is designed as if it will ship on Steam even if release never occurs. The architecture anticipates achievements, Steam Input, Steam Deck, cloud saves, optional Steam inventory/market integration, player trading, an authoritative item economy where applicable, a developer-operated store, seasonal events, limited-run developer items, patching, support, security, and release operations.

## Size and efficiency philosophy
The development workspace may be enormous. The release should not be. The player should receive optimized native binaries, compact packaged assets/content, and required platform libraries only. Development tooling, source trees, tests, raw authoring assets, Cargo build products, and internal documentation are not release payload by default.

## Non-goals
- Do not build a general-purpose engine for unrelated games.
- Do not require Python on player machines.
- Do not require a runtime AI model.
- Do not make network services a prerequisite for ordinary single-player play.
- Do not use full level scaling that erases earned progression.
- Do not use procedural generation as an excuse for impossible, incoherent, or obviously random content.
- Do not treat a scaffold folder as proof that its feature exists.
