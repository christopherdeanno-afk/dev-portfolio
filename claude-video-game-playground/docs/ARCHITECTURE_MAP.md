# Architecture Map

This document answers **where work belongs**. The file tree remains the primary topology authority; this map explains responsibility boundaries between major branches.

## Root control documents
`PROJECT_CHARTER.md`, `PRODUCT_VISION.md`, `GAME_DESIGN_BIBLE.md`, `TECHNICAL_VISION.md`, `ARCHITECTURE_MAP.md`, `DEPENDENCY_MAP.md`, and `IMPLEMENTATION_ORDER.md` define project-wide product intent, technical boundaries, ownership, dependency direction, and sequencing.

## `project_control/`
Current state, claims, authority/supersession, TODOs, risks, release blockers, handoff, evidence indexes, pass lifecycle, semantic routing, and Russian Doll control-plane records. Do not put game implementation here.

## `src/`
Shipping Rust source architecture. Anything that executes as game/runtime logic belongs under the appropriate owner inside `src/`. Development-only automation belongs under `tools/` or `scripts/`, not `src/`.

Primary domains:
- `app/`: process bootstrap and application lifecycle.
- `runtime/`: main loop, timing, scheduling, events/jobs/resources/runtime infrastructure.
- `platform/`: OS/hardware abstraction and low-level backends.
- `rendering/`, `audio/`, `input/`: presentation/device-facing game-owned systems.
- `game/`: high-level session states and player-facing orchestration.
- `world/`, `town/`, `dungeon/`: live persistent world-area runtime.
- `generation/`: deterministic procedural algorithms, validators, repair, RNG/versioning.
- `npc/`, `narrative/`, `quests/`: characters, structured truth, story/quest runtime.
- `combat/`, `enemies/`, `bosses/`, `minibosses/`: encounter systems.
- `items/`, `inventory/`, `loot/`, `shops/`, `progression/`, `difficulty/`: rewards, ownership inside local gameplay, power growth, tuning.
- `secrets/`, `traps/`, `puzzles/`, `environmental_interactions/`: discovery/environment mechanics.
- `save/`, `replay/`, `compatibility/`: persistence, deterministic reproduction, compatibility runtime.
- `ui/`, `settings/`, `accessibility/`, `localization/`, `tutorial/`, `cutscenes/`: player presentation/configuration.
- `online/`, `economy/`, `platform_services/`, `events/`: client-side remote/platform/economy/event integration.
- `diagnostics/`, `telemetry/`, `crash_reporting/`, `devtools_runtime/`: observability and development/runtime diagnostics.
- `content_updates/`: versioned content-patch activation/rollback.
- `modding/`: future controlled mod/content-pack boundary.
- `extensions/`: reserved source extension points only when no existing runtime owner fits.

## `content/`
Shipped structured data vocabulary used by procedural systems. Algorithms do not live here. Libraries include NPC components, narrative fragments/rules, enemies, bosses/minibosses, items, loot, traps, secrets, puzzles, shops, achievements, events, developer-store definitions, world/region/town/dungeon profiles, and reusable templates.

## `assets/`
Visual/audio/font/shader authoring and processing pipeline. `assets/source/` is editable input; `assets/processed/` and approved generated bundles are release candidates. Sprite slots cover player, modular NPC parts, enemies, bosses, items, traps, secrets, puzzles, environments, tilesets, UI, event/seasonal assets, developer items, and cutscenes.

## `schemas/`
Machine-readable contracts for content, saves, configuration, economy, network messages, events, localization, mods, and compatibility. Breaking schema changes require migration/version policy.

## `config/`
Environment/build/runtime/platform/game configuration profiles. Secrets do not live in committed configuration. Large content libraries do not belong here.

## `tools/` and `scripts/`
Development-only executable tooling. Python is expected here. `tools/` owns substantial reusable validation/authoring/simulation/admin/release tools; `scripts/` owns smaller orchestration helpers.

## `tests/`, `fixtures/`, `benchmarks/`, `quality/`, `evidence/`
- `tests/`: executable automated tests.
- `fixtures/`: deterministic reference/input data.
- `benchmarks/`: repeatable performance/scale scenarios.
- `quality/`: manual QA plans, compatibility/certification matrices, release acceptance.
- `evidence/`: retained proof that tests/audits/simulations actually ran.

## `services/` and `infrastructure/`
Optional authoritative remote services and deployment infrastructure. These are not prerequisites for offline play. They own trusted item identity/issuance/ownership, trading/market/store transactions, fraud/reconciliation/audit, and other remote authority where enabled.

## `build/`, `packaging/`, `releases/`, `ci/`, `operations/`
Compilation profiles/intermediates, player package assembly, release channels, automated pipelines, and operational runbooks. Development intermediates are not player payload by default.

## `migrations/`, `recovery/`
Cross-version migration and recovery/rollback/corruption-restoration artifacts. Shipping runtime implementations live under `src/`; these branches own migration/recovery plans, scripts, fixtures, and procedures.

## `docs/`
Cross-cutting human-readable architecture/design/generation/security/production/standard documentation. Local owner README/REQUIREMENTS files remain the local implementation placement truth.

## `extensions/`
Explicit reserved architecture for genuinely unforeseen responsibilities. Use only after confirming no existing owner reasonably fits and following topology change control.

## Placement decision rule
1. Shipping Rust behavior? -> `src/<owner>`.
2. Shipped structured game/generator data? -> `content/<owner>`.
3. Visual/audio/font/shader material? -> `assets/<stage>/<owner>`.
4. Machine-readable structural contract? -> `schemas/`.
5. Development-only executable tooling? -> `tools/` or `scripts/`.
6. Automated verification? -> `tests/`, with fixtures/evidence in their owners.
7. Trusted remote authority? -> `services/` plus `infrastructure/`.
8. Cross-cutting design prose? -> `docs/`.
9. Truly unowned responsibility? -> document the gap, inspect `extensions/`, then use topology change control.

## Pass 3 readiness result
The end-to-end pre-implementation audit found no missing architectural owner for bootstrap/headless execution, new-game creation, load/recovery, world generation roots, first dungeon entry/lazy floor persistence, local item progression, authoritative economy boundaries, content updates, deterministic state hashes, or third-party asset ingestion. No managed topology addition was required.

The architecture is therefore ready to begin the first Rust/headless implementation pass. Remaining unknowns are phase-local implementation decisions recorded in `UNRESOLVED_DECISIONS.md` rather than reasons to redesign the project broadly.
