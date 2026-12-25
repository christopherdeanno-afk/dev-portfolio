# Decision Log

## Pass 0
- Rust ships; Python development-only.
- Custom purpose-built 2D runtime; no full game engine.
- SDL3-class low-level access allowed.
- 25 region/town/dungeon target, 500 lazy floors per major dungeon.
- Persistent generated content remains stable.
- Damped untouched-dungeon adaptation preserves progression advantage.
- Offline core; remote authority only for external-value items.

## Pass 1
- Existing file-tree ownership retained with no topology expansion.
- Major product/subsystem/content/test/service/asset/expansion ownership documented.

## Pass 2
- One primary initial shipping Rust package; no crate-per-folder explosion.
- Planned entries: `src/lib.rs`, `src/main.rs`, `src/app/headless_main.rs`, root Cargo/toolchain/lock files.
- Fixed simulation rate: 60 ticks/sec; interactive catch-up bounded to 5 ticks/frame.
- Logical tile: 16x16 pixels; simulation: 1/256-pixel fixed-point.
- Persistent derivation v1: canonical BLAKE3; PRNG v1: project-owned xoshiro256++.
- Authoritative simulation is single-writer; worker completion order cannot choose world outcome.
- Generated artifacts validate/repair before commit.
- Save data uses explicit versioned DTO/container semantics, integrity, backup, atomic promotion.
- Content IDs stable/namespaced and separate from filenames/display names.
- Sprite collision/gameplay semantics are metadata-driven, never alpha-derived.
