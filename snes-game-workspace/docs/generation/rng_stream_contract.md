# RNG Stream Contract

## v1 PRNG
Persistent procedural randomness uses a project-owned **xoshiro256++ v1** implementation with four 64-bit state words seeded from the 256-bit stable derivation output.

Algorithm behavior is frozen by golden vectors. Any output change requires a new RNG version.

## Named substreams
Examples: overworld, region, town, NPC identity/appearance/history/relationships, narrative/quest/rumor, dungeon N, floor M, layout, rooms, corridors, locks/keys, encounters, enemies, loot, traps, puzzles, secrets, decoration, bosses and replay rewards.

A substream is derived from stable identity, not from execution-order-dependent splitting of a mutable parent.

## Sampling
Range/weighted/shuffle helpers are project-owned/versioned and avoid modulo bias. Use integer/rational sampling where exact rules do not require floats. Weighted pools are canonically ordered before selection.

Adding/removing draws in one stream cannot alter another stream. This is a required regression test.
