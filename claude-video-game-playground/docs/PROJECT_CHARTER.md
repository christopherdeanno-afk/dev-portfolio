# Project Charter

## Mission
Build a commercial-quality, highly specialized native top-down 2D action-adventure with a late-16-bit/SNES-plus presentation, enormous deterministic procedural depth, persistent generated worlds, a large curated content vocabulary, meaningful long-term progression, and optional authoritative online economy services.

The project is designed from the beginning as though it will be finished and released rather than as an MVP that is expected to be discarded or structurally rewritten.

## Hard boundaries
- Custom purpose-built runtime; no full general-purpose game engine.
- Rust owns all shipping game/runtime logic.
- Python is development-only tooling and never a player runtime dependency.
- Runtime generative AI is not required; the game ships structured content/art/audio vocabularies consumed by deterministic generators.
- Steam is a platform adapter, not the foundation of internal game/economy models.
- Core single-player gameplay remains usable offline.
- Persistent generated content must not silently mutate across ordinary updates.
- Player progression must retain real value; difficulty adaptation is damped and old instantiated content does not chase later power.
- Externally valuable/tradable item ownership is authoritative and cannot be minted from editable local saves.

## Destination scope
The architecture targets approximately 25 major regions, about 25 generated towns and 25 associated major dungeons. Each dungeon supports up to 500 lazily generated persistent floors. The game includes combat, enemies/bosses, items/loot/power-ups, secrets/traps/puzzles, NPCs/relationships, structured procedural world truth/story/quests, shops, saves/recovery, accessibility/localization, Steam-ready platform support, content updates, and optional player/developer economy capabilities.

Initial implementation can expose a small subset while using the same finished-product contracts. Subset implementation must not redefine the destination architecture.

## Development philosophy
1. Design destination architecture and responsibilities before implementation.
2. Use the structured tree and Russian Doll documents to route work deterministically.
3. Implement small coherent vertical passes inside existing owners.
4. Treat scaffold presence, implementation, testing and verification as distinct states.
5. Require tests/evidence/current-truth reconciliation before advancing claims.
6. Preserve useful history and record supersession rather than rewriting the past.
7. Scale content only after schemas, validators, deterministic generation and simulation harnesses exist.
8. Allow a huge development workspace while keeping the player release specialized and compact.

## Definition of success
A successful finished project is not merely a generator that can output maps. It is a responsive native game whose generated worlds are coherent, persistent, replayable, solvable, fair at their intended difficulty, content-rich without runtime AI, recoverable across updates, and testable at machine scale.
