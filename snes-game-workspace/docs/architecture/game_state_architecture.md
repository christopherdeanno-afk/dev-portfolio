# Game State Architecture

Application/process state is distinct from gameplay/world state.

Planned high-level states include title, new/load game, overworld, town, dungeon, pause, inventory, shop, dialogue, game over, credits, and controlled transitions.

## Transition contract
- transitions are commands applied at defined lifecycle boundaries;
- entering validates/acquires required state before becoming authoritative;
- failed entry returns to known prior/fallback state;
- exiting performs required persistence/ownership handoff in deterministic order;
- UI submits commands rather than directly replacing world state.

Leaving an area may deactivate runtime entities, but persistent state remains and is not regenerated.

Headless tests must be able to drive relevant game-state transitions without a renderer or physical device.
