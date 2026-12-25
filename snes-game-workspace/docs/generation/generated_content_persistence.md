# Generated Content Persistence

Committed generated content becomes historical world state.

## Generation manifest
Each persistent artifact records:
- artifact ID and owner/world/dungeon/floor identity;
- seed/substream identity;
- hash/RNG/generator versions;
- content-library/schema versions;
- profile IDs and selected component IDs where needed;
- frozen progression/difficulty context where relevant;
- deterministic repair/attempt metadata;
- baseline state hash/checksum;
- persistent player deltas;
- snapshot reference when historical reproduction cannot be guaranteed.

Prefer historical deterministic regeneration + compact deltas when that version remains supported and golden-verified. Use/preserve snapshots when compatibility cannot guarantee reproduction. Storage savings never outrank preserving the player's world.

Generated content stays stable; ungenerated content may use newer eligible versions.
