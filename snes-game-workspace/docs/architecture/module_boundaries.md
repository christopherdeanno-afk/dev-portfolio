# Module Boundaries

The initial shipping implementation is one Rust package whose module tree follows the existing `src/` ownership tree. Semantic folders remain architectural boundaries even when they are not separate Cargo crates.

## Visibility rule
- leaf internals default private;
- cross-leaf access goes through the nearest owner facade;
- cross-domain APIs expose data/commands/events, not another module's internal mutable structures;
- `pub` is reserved for intentional package/external surface; `pub(crate)` is preferred internally;
- a module cannot become a convenience backdoor around ownership.

## Domain responsibilities
- `app/`: executable composition, startup/shutdown, CLI/version.
- `runtime/`: fixed-step loop, timing, event/job/resource infrastructure, lifecycle.
- `platform/`: OS/hardware abstraction/backends.
- `rendering/`, `audio/`, `input/`: presentation/device systems.
- `game/`: high-level session/state composition.
- `world/`, `town/`, `dungeon/`: instantiated spatial/gameplay state.
- `generation/`: deterministic creation/validation/repair; ownership transfers after commit.
- `save/`: persistence, durability, compatibility, recovery.
- domain systems own their semantics.
- `online/`, `economy/`, `platform_services/`, `events/`: optional remote/platform adapters.

## Initial binary composition
- normal player binary: planned `src/main.rs` -> `src/app` -> shared runtime library;
- headless binary: planned `src/app/headless_main.rs` -> same runtime/domain core with headless/mock providers;
- tests link the shared library rather than reimplementing simulation.

## Crate split rule
Future splits require evidence and must mirror existing semantic ownership, justified by measured compile-time, platform linking, unsafe isolation, separately deployed service/binary needs, or real reuse.
