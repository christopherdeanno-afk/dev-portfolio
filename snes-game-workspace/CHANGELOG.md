# Changelog

## Pass 28 — Bounded generated actor combat
- Added generated-session player health, actor health snapshots, contact damage
  with tick immunity, press-edge melee damage/despawn, and `PlayerDefeated`
  freeze for generated Floor 1 sessions.
- Preserved all-25 generated traversal/materialization contracts with actor
  combat state enabled.

## Pass 27 — Route-safe generated actor collision
- Advanced Floor 1 population placement to `valdoth-floor-population-v2`,
  reserving one deterministic player-clearance entrance-to-descent route before
  sampling actor placements.
- Added centered 8x8 solid bodies for generated Floor 1 session actors and
  resolved them through the existing X-then-Y generated-session movement path.
- Verified all 25 generated Floor 1 sessions remain traversable around active
  actor tiles.

## Pass 26 — Generated expedition runtime actors
- Materialized matched generated Floor 1 population descriptors into transient
  generated-expedition session actors with deterministic nonzero session-local
  IDs allocated in placement order.
- Exposed read-only actor snapshots for active/completed Floor 1 and moved
  diagnostic encounter-marker presentation to consume those session snapshots.
- Added all-25-slot contract coverage proving ordered actor materialization and
  preserving the non-claims for AI, collision, combat, loot, persistence, and
  replay/state-hash integration.

## Pass 25 — Runtime art bundle and SDL texture presentation
- Added five verified Kenney-derived 16x16 BMP runtime frames and stable
  `RuntimeArtFrame` identities.
- Kept SDL texture handles private to the optional SDL3 host and preserved flat
  fallback presentation commands.

## Pass 4 — Phase 1 native Rust/headless spine
- Added pinned Rust 1.93.0 one-package Cargo foundation and committed lockfile.
- Added shared normal/headless executable composition, exact 60 Hz tick-only runtime,
  lifecycle failure/clean shutdown boundary, and schema-v1 BLAKE3 state hash.
- Added unit/golden/executable-smoke coverage and retained evidence.
- Kept rendering, SDL, gameplay, generation, persistence, networking, economy, and
  release scope deferred.

## Pass 0 / Bootstrap
- Materialized supplied 11,813-entry architectural tree.
- Populated documentation/data placeholders.
- Installed Russian Doll nested navigation and V5 temporal overlay.
- Recorded scaffold baseline and initial current truth.
