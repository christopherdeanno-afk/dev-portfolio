# Procedural SNES-Plus Game

A custom native 2D action-adventure game and purpose-built runtime, developed
documentation-first. The destination is a commercial-quality, late-16-bit /
SNES-plus top-down action-adventure with a procedurally generated persistent
world — roughly 25 regions, towns, and multi-hundred-floor dungeons — drawn
from a shipped, versioned content vocabulary rather than runtime generative AI.

## Tech stack

- **Rust** (pinned toolchain 1.93.0, edition 2024) — all shipped game runtime
  logic. No general-purpose game engine; the project owns its runtime,
  gameplay, rendering policy, generation, persistence, and validation.
- **SDL3** — optional low-level platform layer (window/input/audio/graphics)
  behind project-owned interfaces, gated by the `sdl3-platform` Cargo feature.
  The default build is fully headless.
- **Python 3** — development-only tooling (asset pipeline verification,
  content import, workspace scaffolding). Never ships in the runtime.
- **JSONL content payload** — the Valdoth compiled content library under
  `content/valdoth/` is real runtime data loaded by the generators.

## Status

Early, verified foundation — not a released game. Per project docs
(`docs/IMPLEMENTATION_ORDER.md`, `CHANGELOG.md`), completed milestones include
the Phase 1 headless runtime spine, deterministic master-seed generation and
RNG streams, atomic versioned saves with corruption recovery, a renderer-neutral
presentation layer, local player/combat/entity/tile-world loops, Xbox
controller input, Valdoth content-catalog integration, generated expedition
sessions, authored dungeon encounter plans, Kenney CC0 starter-art intake, and
bounded generated-actor combat (through pass 28).

Texture-backed SDL3 rendering, audio, networking/online services, and release
packaging are intentionally not implemented yet.

## Build

```bash
cargo build                 # headless runtime + library
cargo test                  # full contract test suite (no SDL3 required)
cargo run --bin procedural-snes-plus-headless
```

The optional SDL3 front-end requires SDL3 discoverable via `pkg-config`:

```bash
cargo build --features sdl3-platform
```

## Layout

- `src/` — Rust library + binaries (`app`, `runtime`, `platform`, `game`,
  `generation`, `rendering`, `save`, `world`, `replay`, `input`, `enemies`,
  `items`).
- `tests/` — contract/integration test suite (unit, headless, determinism,
  generation, recovery).
- `content/valdoth/` — compiled Valdoth content library (JSONL) consumed by
  the deterministic generators.
- `assets/` — asset manifest/registry, Kenney CC0 source sheets, processed
  runtime frames, intake references. Vendor source archives are not committed
  (see `.gitignore`).
- `tools/`, `scripts/` — Python development tooling.
- `docs/` — design bible, technical vision, charter, requirements, roadmap,
  architecture/design/generation/data/standards references.

## Documentation

Start with `docs/PROJECT_CHARTER.md` (scope/non-goals),
`docs/GAME_DESIGN_BIBLE.md` (finished-game target),
`docs/TECHNICAL_VISION.md` (Rust/SDL3/Python boundary), and
`docs/architecture/overview.md` (layer map).

## License

No license accepted yet — see `docs/LICENSE_POLICY.md`. Third-party asset
provenance (CC0 Kenney sheets) is recorded in `assets/asset_manifest.json`.
