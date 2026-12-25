# Dependency Map

## Initial Rust module direction
The first shipping Rust package follows the existing `src/` semantic tree. Dependency direction is enforced by module facades, visibility, review, and tests before any crate split is considered.

```text
platform backends
    -> platform abstraction
        -> runtime primitives
            -> filesystem / serialization / rendering / audio / input
                -> world / entities / environment
                    -> combat / items / NPC / town / dungeon
                        -> progression / difficulty / narrative
                            -> game state composition + UI
                                -> app bootstrap
```

Generation depends on stable IDs/hash/RNG/version contracts, content/schema interpretation, geometry and validators. It does **not** depend on renderer state, wall-clock timing, Steam, or online services.

## Hard dependency rules
1. `platform/` never imports gameplay/domain modules.
2. `runtime/` never depends on high-level game states, narrative, economy, or content-specific enemy/item types.
3. `rendering/`, `audio/`, and `input/` consume domain-neutral commands/snapshots and do not own gameplay truth.
4. `save/` serializes/restores domain state and compatibility metadata; it does not make gameplay decisions.
5. `ui/` submits domain/application commands; it does not directly mutate remote-authoritative economy state.
6. `online/`, `economy/`, and `platform_services/` are optional adapters. Offline simulation must not depend on service availability.
7. Python never appears in the shipping Rust dependency graph.
8. Content data cannot embed arbitrary executable code.
9. Cross-owner imports use the narrowest stable facade possible; deep internal leaf reach-through is prohibited unless explicitly exposed.

## Pass 9 presentation/input boundary

```text
optional SDL3 host events
    -> normalized DeviceInputEvent
        -> project-owned semantic actions/bindings
            -> pure camera/layer/tile/sprite presentation frame
                -> optional SDL3 2D canvas / playback device
```

This is a one-way presentation path. It does not import `RuntimeCore`, generation,
save state, or gameplay/domain modules, and semantic input plus the pure frame
remain headless-testable without SDL.

## Pass 17 local combat-session/actor/tile/status/controller boundary

```text
SDL3 host events
    -> normalized DeviceInputEvent
        -> canonical gamepad button / left-stick / removal values
        -> SemanticInput / ActionState (held + pressed)
            -> LocalGameState::advance (one deterministic local tick)
                -> local health / melee / typed hitbox-hurtbox / solid sentry fixture
                -> local Playing/Defeated phase + temporary Confirm press-edge reset
                -> ordered local actor roster + opaque session-local IDs
                -> semantic floor/wall tile grid
                -> LocalGameSnapshot (read-only)
                    -> application snapshot-to-frame composition
                        -> temporary shape-only health / defeated-state feedback
                        -> pure PresentationFrame
                            -> SDL3 host presentation
```

`LocalGameState` depends on semantic input, coordinates, player health/abilities,
and collision only; it does not depend on SDL, rendering, save, generation, or
content. The application is the only owner that composes game snapshots with
rendering. The SDL host does not import gameplay/domain modules and never owns
simulation mutation. The local phase does not decide checkpoint, narrative,
persistence, or ordinary-death consequences. The roster is game-owned, and it
does not deserialize content or depend on SDL/rendering/save; content actor
archetypes and persistent IDs are future explicit boundaries. The tile grid is
world-owned but remains independent of renderer/tileset/content IDs; content
room layouts and asset-frame resolution are future explicit boundaries.
The temporary status shapes are presentation-only output of immutable health and
phase fields; they do not define final UI, icons, text, localization, retry
instructions, checkpoint policy, or gameplay mutation.
Canonical gamepad normalization remains below `SemanticInput`; fixed stick
hysteresis and wildcard temporary local-controller bindings remain inside the
input owner. `LocalGameState` cannot receive controller IDs, raw axis values,
SDL enums, player assignment, or host-device timing.

## Pass 18 Valdoth content/generation boundary

```text
development-only importer
    -> immutable delivered ZIP + source/package manifest
        -> selected Valdoth JSONL payload
            -> manifest-validated Rust catalog
                -> independent named RNG streams
                    -> stable-ID semantic world slice
                        -> future generated-world artifact / save commitment
```

The importer uses Python only during development. `ValdothPass08Catalog` uses
typed serialization to validate package metadata and the selected Pass 08 JSONL
records; it does not reach into source-workspace documentation or execute
content. `ValdothWorldSliceGenerator` depends only on that catalog, master seed,
and named-stream primitives. It cannot depend on SDL, rendering, input,
wall-clock state, save I/O, actor state, or arbitrary content code. The returned
stable IDs are future inputs to typed terrain/actor/quest/asset consumers and
must be committed with a versioned world artifact before persistence.

## Passes 19–20 generated-expedition boundary

```text
validated Pass 08 catalog + master seed + region slot
    -> semantic world slice (independent selection streams)
        -> independent overworld route stream
        -> independent dungeon room/corridor streams
            -> immutable linked Floor/Wall preview geometry
                -> immutable `GeneratedExpeditionWorld`
                    (seed + content/generator lineage + layouts + anchors)
                    -> `GeneratedExpeditionSession` mutable transient state
                        (semantic ActionState -> X/Y tile collision -> phase)
                        -> borrowed read-only session snapshot
                            -> application diagnostic projection/minimap
                                -> pure PresentationFrame
                                    -> optional SDL3 playable expedition
```

`ValdothExpeditionPreviewGenerator` depends on the existing catalog, master
seed/named-stream primitives, world-owned semantic `TileGrid`, and the narrow
dungeon preview facade. Neither generation owner imports application, SDL,
rendering, input, save I/O, gameplay state, wall-clock state, or arbitrary
content code. The generator constructs the immutable `GeneratedExpeditionWorld`
handoff; `game` may consume that handoff but does not import generator internals
or SDL. The application is the only owner that projects a borrowed session
snapshot into a `PresentationFrame`; the SDL host only normalizes input and
displays it. Pass 20 is transient: the world/session path is not a committed
artifact, save/replay/hash boundary, actor/loot system, or final presentation.

## Planned player-build content boundary

```text
validated archetype / ability / discipline / item content definitions
    -> generic combat ability prerequisite + effect evaluation
        -> player known/readied/passive/mastery/equipment state
            -> deterministic actor capability and loadout projection
                -> combat, world interaction, player-power analysis
                    -> build-affinity-weighted (not exclusive) loot selection
```

Generic reusable ability semantics belong to `combat/abilities`; player-owned
knowledge/loadout/investment belongs to `game/player`; immutable items and affix
definitions belong to `items`; root progression consumes a projection rather
than mutating build state. Content is data over whitelisted typed behavior, not
arbitrary executable code. This is a planned architecture, not an implemented
runtime or save format.

## Generation flow
```text
stable IDs + schemas + content bundles
    -> master seed / stable hash / RNG streams
    -> generation profile + frozen entry context
    -> candidate layout/content
    -> validators
    -> deterministic repair / bounded regeneration
    -> committed artifact + generation manifest
    -> runtime ownership + save persistence
```

## Content flow
```text
schemas + registries
    -> validated source content
        -> deterministic runtime bundles
            -> Rust runtime consumers
```

## Asset flow
```text
source art/audio
    -> development asset tools
        -> normalized metadata + atlases/banks/bundles
            -> runtime resource/render/audio systems
```

## Save flow
```text
runtime domain state
    -> explicit versioned DTOs
        -> manifest + chunks/deltas/snapshots
            -> integrity/checksum/journal/atomic commit
```

Raw Rust memory layout is never persisted.

## Economy trust flow
```text
local game client
    -> authenticated service client
        -> authoritative inventory/ownership/transaction services
            -> durable audit/reconciliation state
```

Local saves never prove authoritative economic ownership.

## Future crate-split gate
A semantic owner becomes a separate crate only with documented evidence such as meaningful compile-time isolation, platform linking needs, unsafe-code containment, independently deployed services/binaries, or real reuse. A split must preserve the same semantic ownership tree.

## Pass 3 transaction boundaries

### New-game creation
```text
user/options + seed/version context
    -> generation candidates
        -> validation/repair
            -> initial world/player save DTOs
                -> atomic initial save commit
                    -> playable session activation
```
No earlier step may expose a loadable authoritative slot.

### First dungeon entry
```text
current progression projection
    -> damped entry scaling
        -> frozen dungeon entry context
            -> floor candidate
                -> validation/repair
                    -> atomic dungeon context + generated floor persistence
                        -> gameplay activation
```
Later player growth cannot feed back into the frozen entry context.

### Existing floor revisit
```text
floor identity
    -> committed generated-content lookup
        -> load baseline + persistent mutations
            -> gameplay
```
A committed floor does not route through generation merely because a newer generator/content pack exists.

### Content update for future content
```text
installed versions + save/parent lineage
    -> compatibility selection
        -> allowed generator/content/schema set
            -> generate future uninstantiated artifact
                -> commit exact selected lineage
```

### Local versus authoritative item boundary
```text
local gameplay item
    -> local item instance ID / local save

trusted purchase/grant/trade authority
    -> authoritative item ID + ownership/provenance
        -> local authoritative reference/cache
```
There is no local-save-only arrow that promotes a local item into authoritative ownership.
