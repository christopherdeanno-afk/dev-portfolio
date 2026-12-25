# Expansion Registry

The architecture intentionally reserves future/unassigned space without claiming those features are committed.

Primary pressure valves:
- `extensions/unassigned_*` — requirements/capabilities not yet routed.
- `extensions/future_*` — gameplay, world, town, dungeon, NPC, story, item, rendering, audio, input, platform, online, economy, liveops, modding, multiplayer/coop, DLC, services, accessibility/localization and third-party integrations.
- `src/extensions` — future shipping source extension boundary.
- Domain-local `expansion/` directories — content/assets/tests/config additions within an existing responsibility.

Rule: **existing semantic owner first**. Expansion areas prevent architectural dead ends; they are not an excuse to bypass responsibility routing or duplicate a subsystem.
