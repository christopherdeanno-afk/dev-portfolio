# Data Flow

## New game
Content libraries + schemas + master seed -> deterministic generators -> validated world/town/NPC/story identities -> persistent save state.

## First dungeon entry
Persistent dungeon identity + player progression snapshot + content/generator versions -> frozen entry difficulty context -> floor generator -> validator/repair -> instantiated floor state -> save manifest/snapshot/delta.

## Normal frame
Input -> action state -> fixed-step simulation -> gameplay events/state changes -> presentation interpolation -> rendering/audio/UI.

## Save
Authoritative local simulation state -> serialization model -> integrity/checksum/journal -> atomic write -> backup policy -> optional Steam Cloud synchronization.

## Economy
Game item representation -> authoritative item reference for transferable value -> remote authority validates ownership/transaction -> client reconciles references. Editable local data never mints authoritative value.
