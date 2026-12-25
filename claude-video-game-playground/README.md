# Procedural SNES-Plus Game

A work-in-progress native 2D top-down action-adventure game written in Rust, aimed at a
late-16-bit ("SNES-plus") look and feel. There is no general-purpose game engine here:
the runtime, deterministic world generation, combat, persistence, and presentation are
custom-built, with an optional SDL3 backend for windowing, input, and textured rendering.

The long-term design target is a procedurally generated world of roughly 25 regions,
towns, and multi-floor dungeons (up to 500 lazily generated persistent floors per major
dungeon), driven by a versioned structured content library. Generation is deterministic
and seed-stable — content that has already been generated does not silently change
across updates.

## Status

Early playable prototype. Currently implemented:

- Deterministic generation: a generated town route and two deterministic dungeon floors
  with authored encounter selection and floor population.
- Combat: enemy chase/patrol AI, telegraphed attacks, player combos and knockback,
  last-stand and retry flow, and contact/melee damage for generated expeditions.
- Local saves: three-slot save/load with atomic-write recovery.
- Art: verified Kenney-derived (CC0) and generated BMP sprite/tileset bundles wired
  through a runtime art pipeline.
- Two presentation modes: flat top-down and a custom 2.5D isometric renderer.
- A headless application mode for simulation/testing without a display.

Not yet implemented: most regions/floors, equipment and non-consumable item effects,
town/NPC/quest systems, audio, and release packaging. The large directory structure in
the design documents reflects the full architectural plan — presence of a planned module
does not mean that capability is implemented.

## Tech stack

- **Rust 1.93.0** (pinned via `rust-toolchain.toml`), edition 2024, single package.
- Dependencies: `serde`/`serde_json`, `blake3`, `getrandom`; optional `sdl3` behind the
  `sdl3-platform` feature (uses pkg-config, `unsafe_textures`).
- **Python 3** (standard library only) for the asset-pipeline and content-import tools.
- Data: JSON Schemas (`schemas/json/`), a JSONL content library (`content/valdoth/`),
  and BMP runtime art (`assets/`).

## Build and run

Requires Rust 1.93.0 (installed automatically by rustup via `rust-toolchain.toml`).
For the graphical client, SDL3 development libraries must be discoverable via
pkg-config.

```sh
cargo build --locked
cargo test --locked
```

Run the playable top-down combat slice (SDL3 required):

```sh
cargo run --locked --features sdl3-platform --bin procedural-snes-plus-game -- --combat-slice
```

The same session rendered by the custom 2.5D isometric renderer:

```sh
cargo run --locked --features sdl3-platform --bin procedural-snes-plus-game -- --combat-slice --isometric
```

Other graphical scenes accept the same `--isometric` flag: `--local-loop`,
`--generated-preview`, and `--generated-expedition` (the latter two take
`-region <1..=25>`, `-seed <64-hex>`, and `-frames <count>` options).

Headless mode (no SDL3 needed):

```sh
cargo run --locked --bin procedural-snes-plus-headless
```

## Repository layout

- `src/` — game and engine source (app/runtime, platform backends, rendering,
  generation, game/world/combat, save/replay, etc.)
- `tests/` — contract, determinism, and recovery test binaries (registered in
  `Cargo.toml`)
- `schemas/json/` — JSON Schemas for content, save, and configuration records
- `content/valdoth/` — versioned structured content library (~137k JSONL records)
- `assets/` — `asset_manifest.json` plus `processed/` runtime art (BMP atlases and
  tilesets); `reference/` and `source/` hold art intake/provenance material
- `tools/asset_pipeline/` — Python tools that build and verify the art bundles
- `scripts/content/` — importer that produced the `content/valdoth/` payload
- `docs/` — design and architecture documentation

## License

No license file is currently provided for the project code. Third-party art derived
from Kenney Game Assets is CC0 (see `assets/reference/KENNEY_ALL_IN_ONE_3_7_0_INTAKE.md`).
