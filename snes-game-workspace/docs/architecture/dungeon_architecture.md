# Dungeon Architecture

The architecture provides 25 persistent major dungeon identities, each capable of up to 500 lazily generated floors. Floor 1 begins at 80x80 tiles and dimensions expand by five tiles on alternating axes.

A dungeon receives a mostly frozen entry difficulty context when first instantiated. Each floor is generated on first reach, validated/repaired, and persisted. Revisited floors remain the same floor and do not silently scale upward with later player growth.

Dungeon runtime owns floor loading/transitions/state, doors/locks/keys, encounters, hazards, traps, puzzles, secrets, bosses, checkpoints, discovery, revisits, replay rewards, records, and persistence integration.
