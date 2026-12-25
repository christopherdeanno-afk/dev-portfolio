# Technical Vision

## Shipping runtime boundary
Everything that constitutes released game logic is native Rust. Players do not need Rust, Cargo, LLVM, Python, or an assembler installed. SDL3 or a similarly thin low-level library may provide OS/hardware access for windows, input devices, audio devices, timing, and graphics/platform integration. It is infrastructure, not the game engine; project code owns all game-specific systems.

Python remains development-only and may be used for Russian Doll, scaffolding, asset/content processing, simulation, validation, migrations, analysis, administration, and build/release orchestration.

## Accepted Rust package strategy — pre-code contract
The initial game implementation uses **one primary shipping Rust package** rooted at the project root. The existing `src/` tree is the semantic module tree of that package rather than a demand for one Cargo crate per folder.

Planned package entry files, created only when implementation begins:

```text
Cargo.toml
Cargo.lock
rust-toolchain.toml
src/lib.rs
src/main.rs
src/app/headless_main.rs
```

`src/lib.rs` exposes the existing semantic module tree. `src/main.rs` is the normal player entry and `src/app/headless_main.rs` is the headless binary entry; both delegate to the same app/runtime/domain core.

This single-package start is intentional: it preserves the predesigned tree, avoids premature crate fragmentation, supports narrow module facades/visibility, and keeps whole-program optimization simple. A future crate split requires measured justification and must preserve semantic ownership rather than create a parallel architecture. Optional authoritative backend services may become separate Rust packages under their existing `services/<owner>/` folders when activated.

## Toolchain reproducibility
- Pin an exact supported Rust toolchain in `rust-toolchain.toml` when code begins.
- Commit `Cargo.lock`.
- Build/test with `--locked` except during explicit dependency-update work.
- Dependency updates require license/security/size/regression review.
- Floating dependency resolution is not a reproducible release process.

### Implementation dependency record
- `rust-toolchain.toml` pins Rust **1.93.0**, the build host toolchain selected for
  the first verified native build.
- `Cargo.lock` is committed and normal verification uses `--locked`.
- `blake3` **1.8.7** owns authoritative-state hashing and stable derivation;
  `getrandom` **0.4.3** owns fresh-world OS entropy only.
- `serde` **1.0.229** with derive and `serde_json` **1.0.151** own narrowly
  scoped, typed loading of versioned structured content manifests and JSONL
  records. They do not serialize arbitrary runtime memory or define save DTO
  policy; malformed content is rejected through typed errors.
- Optional `sdl3` **0.18.4** is the selected narrow host binding for the first
  graphical test room. It discovers the installed SDL3 through `pkg-config` and
  is feature-gated so ordinary headless verification has no SDL linkage or device
  requirement. SDL remains infrastructure, not a game engine.

## Dependency policy
Prefer the standard library and small auditable crates. Every runtime dependency must have an owner, purpose, license review, and size/security justification.

Expected dependency classes, subject to implementation-time upstream verification:
- SDL3 binding or narrow FFI wrapper for platform/device access;
- structured serialization support;
- BLAKE3-compatible hashing/checksums;
- optional compact compression;
- structured logging/tracing;
- Steam/platform SDK adapter when that phase begins.

The persistent PRNG itself is project-owned/version-frozen rather than delegated to a dependency whose algorithm may change.

## Build model
Maintain source in Rust. Assembly is compiler output, not the manually maintained source language for the whole project.

```text
Rust source
  -> rustc / LLVM
  -> optimized IR
  -> object code / optional emitted assembly
  -> link + LTO + dead-code elimination
  -> strip player build
  -> native executable
  -> packaged content/assets
  -> Steam/platform release
```

RAM-backed build storage such as Linux `tmpfs` is allowed as a development optimization. Benchmark size-oriented and speed-oriented release profiles. Hand-written assembly is reserved for profiled hot paths only.

## Deterministic simulation baseline
- Fixed logical simulation rate: **60 ticks/second**.
- Simulation truth advances in integer tick numbers, not wall-clock seconds.
- Presentation/render rate is independent and may interpolate between completed states.
- Headless mode runs exact requested ticks unpaced and wall-clock independent.
- Interactive catch-up is capped at **5 ticks per rendered frame**; excess wall-time debt is diagnosed/dropped rather than creating an unbounded catch-up spiral.
- Pause/focus/suspend behavior is explicit.

## Deterministic generation baseline
A save receives a **256-bit master world seed**. Persistent domain seeds are derived from canonical versioned inputs with a BLAKE3-based derivation function. The v1 PRNG is project-owned **xoshiro256++**, seeded from derived 256-bit state. Hash and PRNG behavior require golden vectors.

Named substreams isolate overworld, towns, NPC identity, narrative, each dungeon, each floor, layout, encounters, loot, traps, secrets, decoration, replay rewards, and other domains. Adding decoration draws cannot reorder enemies or loot.

## World/coordinate baseline
- Logical tile size: **16 x 16 logical pixels**.
- Simulation coordinates use fixed-point integers.
- One logical pixel = **256 subpixel units**.
- One tile = **4096 subpixel units**.
- Tile coordinates are signed integer grid coordinates.
- World positions use signed 32-bit fixed-point storage with 64-bit arithmetic intermediates.
- Floating-point conversion occurs only at the presentation/render boundary.
- Collision shapes are authored metadata; they are never inferred from sprite alpha.

## Threading baseline
Authoritative gameplay mutation is single-writer and deterministically ordered. Background jobs may prepare immutable/candidate results, but only the simulation owner commits results at deterministic boundaries; worker completion order cannot choose persistent world outcomes.

## Persistence/content baseline
Generated content is version-aware. Saves support manifests, explicit DTO serialization, deltas/snapshots where needed, migrations, backups, integrity, atomic promotion, corruption detection, and compatibility routing. Already-generated persistent gameplay does not silently mutate under newer generator/content versions.

The release contains processed structured content libraries/assets, not authoring trees. Runtime code does not call generative AI.

Pass 18 introduces the first imported source-content package:
`content/valdoth/valdoth_package_manifest.json` inventories the delivered Pass
08 JSONL payload and preserves the delivered ZIP only as historical evidence.
The initial Rust catalog loads a deliberately narrow 10,000-record semantic
slice while remaining able to accept a packaged content root. The source ZIP,
Python importer, Russian Doll navigation, and development evidence are not
player-runtime inputs and must not ship in a player package.

## Presentation/input/audio
The renderer is purpose-built for tile maps, sprite batching, animation, camera, layers, palettes, modest lighting/shadows, particles/effects, text and UI. Audio uses a small project-owned mixer abstraction. Input separates physical devices from semantic actions and supports remapping, deadzones, rumble, buffering, Steam Input adapters, accessibility assists, and replay capture.

## Chosen 2D rendering route
The initial renderer is project-owned and uses SDL3's accelerated renderer/texture
API through the narrow platform facade. The project owns the render-command model,
camera, layer order, tile and sprite batching, animation, palette/effect rules,
text/UI composition, and performance budgets; SDL3 supplies the window, device,
texture, and presentation primitives. It is not a general-purpose engine hidden
behind an SDL call.

`wgpu` and SDL3 raw-window-handle integration are deliberately **not** part of the
initial renderer. They remain a possible future replacement only if a retained
cross-platform prototype and profiling evidence show that the SDL3 route cannot
meet an identified visual, performance, or platform requirement. Such a change
requires an explicit architecture decision, device-loss/window-lifecycle design,
and clean-target validation; it is not an incidental dependency addition.

## SDL3 shipping packaging contract
The `pkg-config`-discovered SDL3 installation is a development/build-host input,
not a player prerequisite. Each release package must include the exact
platform-appropriate SDL3 runtime that was tested with that build, its applicable
license material, and the game assets. It must not ship development headers,
`pkg-config` metadata, Rust/Cargo tooling, or rely on the customer having SDL3
installed.

- Windows: place the matching `SDL3.dll` beside the game executable.
- macOS: place the matching SDL3 framework/dynamic library in the signed app
  bundle's `Contents/Frameworks`, then sign/notarize the complete bundle.
- Linux and Steam Deck: place the matching SDL3 shared library under the game
  package's relative `lib/` directory and link the executable with a relative
  runtime lookup such as `$ORIGIN/lib`; validate it in a clean Steam Linux Runtime
  and Steam Deck environment.

The future release pipeline owns copying, version recording, hashes, license
notices, signing, and clean-host launch tests. SDL3 package assembly is planned
work, not a capability already implemented by the current test room.

## Online/economy boundary
Local single-player stays offline-capable. Remote services are optional and authoritative only for identities/transactions that have external value. Steam is an adapter rather than the internal game/economy model.

## Error/failure model
Expected failures return typed errors rather than panicking. Release builds may use `panic = "abort"`; normal malformed content, save I/O failure, device loss, and optional network failure therefore cannot depend on unwinding. Fatal invariant violations capture diagnostics and must not overwrite known-good save data.

## Testing/release
Headless simulation must exercise deterministic runtime, generation, save/load, progression, and as much gameplay logic as practical. Player builds exclude source, Python tooling, raw source art, tests, fixtures, experiments, profiling data, internal/admin docs, Cargo target trees, and debug symbols unless explicitly required.
