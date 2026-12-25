# Player Build Architecture — Planned Content-Ready Contract

## Status and authority

This is an accepted planning direction for future implementation. It is **not**
an implemented player-build, save, schema, content library, archetype list, or
magic-lore decision. The small Pass 11/12 local combat fixture remains the only
implemented player ability behavior.

This document intentionally avoids canonizing player-facing archetype names or
the metaphysical source of mortal magic. Those belong to authored content and
authorial decisions.

## Experience target

Valdoth uses a classless character core with soft starting archetypes. The
player experience is:

```text
I began as this kind of person.
    -> I learned these things.
    -> I found this equipment.
    -> I discovered unusual abilities.
    -> I built this character.
```

The system must support readable Zelda-like action combat, meaningful discovery
and loot, deliberate hybrid builds, replayability, and long-term dungeon
growth. It must not become a permanent-class gate, a cooldown-bar MMO, or a
spreadsheet of tiny percentage nodes.

## Planned model

```text
Origin archetype (starting package only)
    -> base attributes + resource capacities + starting kit
    -> learned skills / spells / passives / proficiencies
    -> readied active loadout + passive selections
    -> equipped items and validated item modifiers
    -> emergent player build
```

- An origin archetype is immutable historical/provenance data for a character's
  beginning. It grants an initial package and may select early training routes;
  it is not a permanent equipment or ability permission flag.
- A build is defined by current learned capabilities, mastery/investment,
  equipped loadout, and equipment—not by the origin alone.
- The exact player-facing archetype names remain authored-content decisions.

## Capability rules, not hard classes

Future abilities/equipment use validated composable prerequisites such as
attributes, resources, proficiency/mastery, learned discipline, equipment
family/tag, prerequisite ability, stance, quest/training knowledge, or an
explicit mutually exclusive choice. A future `class == ...` check is forbidden
unless a separately documented gameplay exception proves it necessary.

This permits understandable hybrid tradeoffs: not every combination must be
optimal, but incompatibility must arise from mechanics rather than an arbitrary
character-creation label.

## Ability and loadout contract

One reusable, content-defined `AbilityDefinition` must be usable by player,
NPC, enemy, elite, or boss actors subject to their capabilities and balance
rules. It must use stable semantic IDs, never display text or asset filenames.

Player-specific state will distinguish:

- **known** abilities: permanently learned knowledge and its acquisition
  provenance;
- **readied** active abilities: the constrained immediately usable loadout;
- **selected** passives/mastery traits: no extra moment-to-moment buttons;
- **temporary grants**: equipment/relic/world access that cannot silently turn
  into permanent knowledge.

The exact active-slot count, button map, casting interruption model, and final
resource UX are intentionally unresolved until input, UI, and playtest evidence
exist. The stable rule is a small readable active budget, not a keyboard full of
combat skills.

## Skills, mastery, and attributes

The future content model supports weapon techniques, general martial skills,
finesse/exploration skills, magic disciplines/spells, passives/masteries, and
utility/world-interaction abilities.

Attributes must remain a small, comprehensible foundation with multiple useful
scaling paths and no trap-stat design. Exact names, count, formulas, and final
resource model are unresolved. General advancement, specific mastery, equipment
power, and permanent world/dungeon rewards may contribute separately to player
power. Mastery should reward meaningful milestones/use patterns, not degenerate
repetition of a weak action.

## Magic without invented canon

A `MagicDisciplineDefinition` may express stable ID, resource/cost policy,
casting requirements, spell/effect families, utility, risk, equipment affinity,
mastery, prerequisite relationships, presentation requirements, and optional
lore/cultural/legal associations. Mechanical discipline data is separate from
an authorial explanation of the source of mortal magic.

The relationship of mortal magic to Aelyra, Varkhul, Nhalor, the Sundering, and
the Wounds remains explicitly unresolved unless authored content decides it.
Do not infer it from gameplay tags.

## Items and generated loot

Item definitions remain distinct from item instances. Equipment/affixes must
reference whitelisted stable ability/modifier hooks, such as a cost change,
behavior variant, discipline affinity, temporary grant, or conditional effect;
they cannot embed arbitrary code or asset filenames.

Loot generation may use a transparent build-affinity weighting signal to create
meaningful opportunities. It must retain intentionally nonzero off-build,
alternate-build, culture/region/dungeon, and discovery pools. It must never
reduce to “the player uses an axe, so only axes drop.”

## Acquisition, retraining, death, and persistence

Acquisition must support both systematic and discovery routes: trainers,
institutions, books/records, quests, dungeons, equipment/relics, treasures,
and other future authored sources. Important exploration routes require
alternative solutions rather than mandatory build taxes.

Retraining should redistribute eligible advancement investments or prepared
specialization without erasing the historical fact that knowledge was found.
Early experimentation should be inexpensive; later retraining can have a
reasonable authored cost/institution. Ordinary hero death should not erase a
developed build; exact death/checkpoint and temporary dungeon consequences are
separate unresolved design work.

All persistent build identities, learned capabilities, versions, acquisition
records, migrations, and compatibility lineage need explicit versioned save
contracts before implementation. A released skill ID must not silently acquire
an incompatible meaning.

## Validation requirements

Content tooling must reject invalid IDs/references, cycles and unreachable
prerequisites, invalid equipment requirements, impossible costs, incompatible
tags, orphaned skills, duplicate ownership, invalid loot modifier references,
and known infinite-loop or permanent-invulnerability combinations. Balance
simulation/property testing follows after real effect semantics exist.

## Sequenced future work

1. Define stable schema/ID envelopes, prerequisite grammar, ability/discipline
   definitions, acquisition records, modifier hooks, and validation contracts.
2. Integrate the incoming content workspace as source input; compile validated
   authored/generated bundles without importing the authoring workspace itself
   into the shipped runtime tree.
3. Implement deterministic player build state, known/readied loadouts,
   capability evaluation, and typed effect dispatch behind explicit runtime
   boundaries.
4. Add combat, equipment, trainer/discovery, UI/input, and NPC/enemy reuse one
   bounded vertical slice at a time.
5. Add versioned save/replay/state-hash integration, migrations, balance tools,
   and representative validated content only after the persistent-state decision
   is explicit.

No stage is complete from documents, data shapes, or a handful of fixtures
alone; each needs code, validation, tests, evidence, and Russian Doll closure.
