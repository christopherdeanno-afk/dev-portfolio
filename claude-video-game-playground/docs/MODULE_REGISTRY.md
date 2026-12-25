# Module Registry

The top-level shipping/runtime domains are reserved under `src/`. Their local READMEs/requirements are the detailed responsibility authority.

- `src/app` — application bootstrap/lifecycle composition.
- `src/runtime` — main loop/timing/state/resources/execution mechanics.
- `src/platform` — OS/hardware abstraction plus headless/mock backends.
- `src/rendering`, `src/audio`, `src/input`, `src/ui` — presentation and player I/O.
- `src/game` — high-level game-state/player composition.
- `src/world`, `src/town`, `src/dungeon` — instantiated spatial/game state.
- `src/generation` — deterministic generation/version/validation/repair.
- `src/save`, `src/replay`, `src/compatibility` — persistence/reproduction/compatibility.
- `src/items`, `src/inventory`, `src/loot`, `src/progression`, `src/difficulty` — progression/equipment/reward semantics.
- `src/combat`, `src/enemies`, `src/bosses`, `src/minibosses` — combat actors.
- `src/npc`, `src/narrative`, `src/quests` — persistent people/world truth/story/objectives.
- `src/secrets`, `src/traps`, `src/puzzles`, `src/environmental_interactions` — exploration/interactions.
- `src/shops` — NPC/local shops.
- `src/online`, `src/economy`, `src/platform_services`, `src/events` — optional network/platform/economy/live capabilities.
- `src/settings`, `src/accessibility`, `src/localization`, `src/tutorial`, `src/cutscenes`, `src/achievements` — player experience support.
- `src/diagnostics`, `src/crash_reporting`, `src/telemetry`, `src/devtools_runtime` — diagnostics/development/optional reporting.
- `src/content_updates`, `src/modding`, `src/extensions` — update/future extension boundaries.

This registry maps ownership; it does not claim implementation.
