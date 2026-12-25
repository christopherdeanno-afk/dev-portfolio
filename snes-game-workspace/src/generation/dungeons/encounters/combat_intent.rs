//! Deterministic combat-intent binding for an authored encounter plan.
//!
//! This translates already selected enemy archetypes into their authored
//! readable behaviors and selects an authored difficulty profile. It does not
//! spawn actors, set health or damage, execute AI, resolve attacks, or make a
//! claim that combat is playable yet.

use super::{
    GeneratedDungeonEncounterPlan, ValdothEncounterCatalog, ValdothEncounterError,
    select_weighted_reference,
};
use crate::generation::{
    master_seed::MasterSeed,
    rng_streams::{NamedStream, StreamDomain, derive_rng},
    stream_derivation::StreamIdentityPart::{Number, Text},
};

/// Frozen version of the authored dungeon combat-intent selection algorithm.
pub const VALDOTH_DUNGEON_COMBAT_INTENT_VERSION: &str = "valdoth-dungeon-combat-intent-v1";

/// One behavior, including the player-readable response supplied by authored
/// content. This is a descriptor only; it has no runtime attack state.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedEnemyBehaviorIntent {
    behavior_id: String,
    behavior_kind: String,
    telegraph: String,
    counterplay: String,
    difficulty_cost_micros: u64,
    epoch_affinity: u8,
}

impl GeneratedEnemyBehaviorIntent {
    #[must_use]
    pub fn behavior_id(&self) -> &str {
        &self.behavior_id
    }

    #[must_use]
    pub fn behavior_kind(&self) -> &str {
        &self.behavior_kind
    }

    #[must_use]
    pub fn telegraph(&self) -> &str {
        &self.telegraph
    }

    #[must_use]
    pub fn counterplay(&self) -> &str {
        &self.counterplay
    }

    #[must_use]
    pub const fn difficulty_cost_micros(&self) -> u64 {
        self.difficulty_cost_micros
    }

    #[must_use]
    pub const fn epoch_affinity(&self) -> u8 {
        self.epoch_affinity
    }
}

/// Read-only authored difficulty context for one generated Floor 1 encounter.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedEncounterDifficultyIntent {
    profile_id: String,
    epoch: u8,
    budget_micros: u64,
    pressure_tags: Vec<String>,
    design_note: String,
}

impl GeneratedEncounterDifficultyIntent {
    #[must_use]
    pub fn profile_id(&self) -> &str {
        &self.profile_id
    }

    #[must_use]
    pub const fn epoch(&self) -> u8 {
        self.epoch
    }

    #[must_use]
    pub const fn budget_micros(&self) -> u64 {
        self.budget_micros
    }

    #[must_use]
    pub fn pressure_tags(&self) -> &[String] {
        &self.pressure_tags
    }

    #[must_use]
    pub fn design_note(&self) -> &str {
        &self.design_note
    }
}

/// One selected enemy's authored role and readable combat behaviors.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedEnemyCombatIntent {
    enemy_archetype_id: String,
    role: String,
    behaviors: Vec<GeneratedEnemyBehaviorIntent>,
}

impl GeneratedEnemyCombatIntent {
    #[must_use]
    pub fn enemy_archetype_id(&self) -> &str {
        &self.enemy_archetype_id
    }

    #[must_use]
    pub fn role(&self) -> &str {
        &self.role
    }

    #[must_use]
    pub fn behaviors(&self) -> &[GeneratedEnemyBehaviorIntent] {
        &self.behaviors
    }
}

/// Immutable authored behavior and difficulty binding for one encounter plan.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedDungeonCombatIntent {
    generator_version: String,
    content_version: String,
    dungeon_slot: u8,
    floor_number: u16,
    encounter_package_id: String,
    difficulty: GeneratedEncounterDifficultyIntent,
    enemies: Vec<GeneratedEnemyCombatIntent>,
}

impl GeneratedDungeonCombatIntent {
    #[must_use]
    pub fn generator_version(&self) -> &str {
        &self.generator_version
    }

    #[must_use]
    pub fn content_version(&self) -> &str {
        &self.content_version
    }

    #[must_use]
    pub const fn dungeon_slot(&self) -> u8 {
        self.dungeon_slot
    }

    #[must_use]
    pub const fn floor_number(&self) -> u16 {
        self.floor_number
    }

    #[must_use]
    pub fn encounter_package_id(&self) -> &str {
        &self.encounter_package_id
    }

    #[must_use]
    pub const fn difficulty(&self) -> &GeneratedEncounterDifficultyIntent {
        &self.difficulty
    }

    #[must_use]
    pub fn enemies(&self) -> &[GeneratedEnemyCombatIntent] {
        &self.enemies
    }
}

/// Binds the first playable floor's selected plan to authored behavior and
/// difficulty records with an isolated named stream.
#[derive(Default)]
pub struct ValdothDungeonCombatIntentGenerator;

impl ValdothDungeonCombatIntentGenerator {
    /// Generates immutable authored combat intent for a selected Floor 1 plan.
    pub fn generate(
        &self,
        catalog: &ValdothEncounterCatalog,
        master_seed: MasterSeed,
        encounter: &GeneratedDungeonEncounterPlan,
    ) -> Result<GeneratedDungeonCombatIntent, ValdothEncounterError> {
        if encounter.floor_number() != 1 {
            return Err(ValdothEncounterError::InvalidRecord {
                id: encounter.encounter_package_id().to_owned(),
                detail:
                    "combat-intent v1 is intentionally limited to the generated Floor 1 handoff"
                        .to_owned(),
            });
        }
        let epoch = 1_u8;
        let identity = [
            Text("valdoth"),
            Text("dungeon_combat_intent"),
            Number(u64::from(encounter.dungeon_slot())),
            Number(u64::from(encounter.floor_number())),
            Text(encounter.encounter_package_id()),
        ];
        let mut difficulty_stream = derive_rng(
            master_seed,
            NamedStream::new(
                StreamDomain::Custom("encounter.combat_intent.difficulty"),
                VALDOTH_DUNGEON_COMBAT_INTENT_VERSION,
                &identity,
            ),
        )?;
        let profiles = catalog
            .difficulty_profiles
            .get(&encounter.dungeon_slot())
            .ok_or(ValdothEncounterError::MissingCandidates {
                subject: "difficulty profiles",
                dungeon_slot: encounter.dungeon_slot(),
                floor_number: encounter.floor_number(),
                detail: "no profiles were loaded for the selected dungeon".to_owned(),
            })?;
        let candidates = profiles
            .iter()
            .filter(|profile| profile.supports(encounter.dungeon_slot(), epoch))
            .collect::<Vec<_>>();
        let profile = select_weighted_reference(
            &mut difficulty_stream,
            &candidates,
            "difficulty profiles for the Floor 1 epoch",
            encounter.dungeon_slot(),
            encounter.floor_number(),
            crate::enemies::difficulty::EnemyDifficultyProfileDefinition::selection_weight_micros,
        )?;

        let enemies = encounter
            .enemies()
            .iter()
            .map(|enemy| {
                let behaviors = enemy
                    .behavior_refs()
                    .iter()
                    .map(|behavior_id| {
                        let behavior = catalog.enemy_behaviors.get(behavior_id).ok_or_else(|| {
                            ValdothEncounterError::InvalidRecord {
                                id: enemy.archetype_id().to_owned(),
                                detail: format!(
                                    "selected behavior reference {behavior_id} was not loaded"
                                ),
                            }
                        })?;
                        if !behavior.supports(encounter.dungeon_slot(), enemy.role()) {
                            return Err(ValdothEncounterError::InvalidRecord {
                                id: enemy.archetype_id().to_owned(),
                                detail: format!(
                                    "selected behavior reference {behavior_id} does not support dungeon {} and role {}",
                                    encounter.dungeon_slot(),
                                    enemy.role()
                                ),
                            });
                        }
                        Ok(GeneratedEnemyBehaviorIntent {
                            behavior_id: behavior.id().to_owned(),
                            behavior_kind: behavior.behavior_kind().to_owned(),
                            telegraph: behavior.telegraph().to_owned(),
                            counterplay: behavior.counterplay().to_owned(),
                            difficulty_cost_micros: behavior.difficulty_cost_micros(),
                            epoch_affinity: behavior.epoch_affinity(),
                        })
                    })
                    .collect::<Result<Vec<_>, ValdothEncounterError>>()?;
                Ok(GeneratedEnemyCombatIntent {
                    enemy_archetype_id: enemy.archetype_id().to_owned(),
                    role: enemy.role().to_owned(),
                    behaviors,
                })
            })
            .collect::<Result<Vec<_>, ValdothEncounterError>>()?;

        Ok(GeneratedDungeonCombatIntent {
            generator_version: VALDOTH_DUNGEON_COMBAT_INTENT_VERSION.to_owned(),
            content_version: super::VALDOTH_TACTICAL_ECOLOGY_CONTENT_VERSION.to_owned(),
            dungeon_slot: encounter.dungeon_slot(),
            floor_number: encounter.floor_number(),
            encounter_package_id: encounter.encounter_package_id().to_owned(),
            difficulty: GeneratedEncounterDifficultyIntent {
                profile_id: profile.id().to_owned(),
                epoch,
                budget_micros: profile.budget_micros(),
                pressure_tags: profile.pressure_tags().to_vec(),
                design_note: profile.design_note().to_owned(),
            },
            enemies,
        })
    }
}
