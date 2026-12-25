# Save Architecture

Local saves are authoritative for offline single-player world state but never prove externally valuable transferable item ownership.

## Logical save package
Contains:
- magic/format identifier;
- save-format version;
- game/build compatibility metadata;
- master seed;
- hash/RNG/generator/content/schema versions;
- manifest and state chunk table;
- player/world/town/NPC/narrative/dungeon/floor/inventory/settings chunks;
- per-chunk integrity hashes/checksums;
- optional compression;
- references to remote-authoritative economic items.

The physical v1 packaging (single container vs transactional directory/container) is deferred, but logical semantics/atomicity are fixed.

## Serialization
Explicit DTO/schema representations only. Never raw Rust memory layout, pointers, backend handles, or unordered map iteration.

## Atomic commit
Write a new candidate, flush, verify integrity, then atomically promote while retaining at least one known-good recovery/backup path. Failed save must not destroy prior good data.

## Generated artifacts
Record stable identity, seeds/substreams, hash/RNG/generator/content/schema versions, selected IDs, frozen context and either reproducible baseline+delta data or a snapshot when historical regeneration cannot be guaranteed.

## Migration/cloud
Migrations preserve a pre-migration backup and fail safely. Steam Cloud is optional; conflicts are explicit and offline play remains supported.
