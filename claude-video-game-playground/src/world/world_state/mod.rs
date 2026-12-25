//! Immutable runtime-world input for a bounded generated expedition session.
//!
//! This type owns semantic geometry and generation lineage after generation
//! has completed. It deliberately has no player, renderer, input, save I/O, or
//! gameplay mutation; `game` owns an active session over this data.

use std::fmt;

use crate::{
    generation::{
        dungeons::{
            encounter_population::GeneratedFloorPopulation,
            encounters::{
                GeneratedDungeonEncounterPlan, combat_intent::GeneratedDungeonCombatIntent,
            },
        },
        master_seed::MasterSeed,
    },
    world::{
        coordinates::TileCoord,
        tiles::{TileGrid, TileKind},
    },
};

/// The currently active geometry slice of a generated expedition.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ExpeditionArea {
    OverworldRoute,
    DungeonFloorOne,
    DungeonFloorTwo,
}

/// The immutable semantic layout and anchors for one exploration area.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ExpeditionAreaLayout {
    tiles: TileGrid,
    arrival: TileCoord,
    objective: TileCoord,
}

impl ExpeditionAreaLayout {
    #[must_use]
    pub const fn tiles(&self) -> &TileGrid {
        &self.tiles
    }

    #[must_use]
    pub const fn arrival(&self) -> TileCoord {
        self.arrival
    }

    #[must_use]
    pub const fn objective(&self) -> TileCoord {
        self.objective
    }
}

/// Exact generator/content lineage used to create a transient expedition
/// session. It is immutable metadata now; persistence is a later explicit
/// boundary.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ExpeditionGenerationLineage {
    content_version: String,
    world_slice_generator_version: String,
    expedition_preview_generator_version: String,
    dungeon_preview_generator_version: String,
}

impl ExpeditionGenerationLineage {
    #[must_use]
    pub fn new(
        content_version: String,
        world_slice_generator_version: String,
        expedition_preview_generator_version: String,
        dungeon_preview_generator_version: String,
    ) -> Self {
        Self {
            content_version,
            world_slice_generator_version,
            expedition_preview_generator_version,
            dungeon_preview_generator_version,
        }
    }

    #[must_use]
    pub fn content_version(&self) -> &str {
        &self.content_version
    }

    #[must_use]
    pub fn world_slice_generator_version(&self) -> &str {
        &self.world_slice_generator_version
    }

    #[must_use]
    pub fn expedition_preview_generator_version(&self) -> &str {
        &self.expedition_preview_generator_version
    }

    #[must_use]
    pub fn dungeon_preview_generator_version(&self) -> &str {
        &self.dungeon_preview_generator_version
    }
}

/// A generated area did not expose a valid, walkable anchor tile.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum GeneratedWorldError {
    InvalidRegionSlot(u8),
    ArrivalNotFloor {
        area: ExpeditionArea,
        tile: TileCoord,
    },
    ObjectiveNotFloor {
        area: ExpeditionArea,
        tile: TileCoord,
    },
    EncounterDungeonMismatch {
        world_region_slot: u8,
        encounter_dungeon_slot: u8,
    },
    EncounterFloorMismatch {
        expected_floor: u16,
        encounter_floor: u16,
    },
    FloorOneEncounterAlreadyAttached,
    PopulationRequiresEncounterPlan,
    CombatIntentRequiresEncounterPlan,
    PopulationDungeonMismatch {
        world_region_slot: u8,
        population_dungeon_slot: u8,
    },
    PopulationFloorMismatch {
        expected_floor: u16,
        population_floor: u16,
    },
    PopulationEncounterMismatch {
        world_encounter_package_id: String,
        population_encounter_package_id: String,
    },
    FloorOnePopulationAlreadyAttached,
    CombatIntentDungeonMismatch {
        world_region_slot: u8,
        combat_intent_dungeon_slot: u8,
    },
    CombatIntentFloorMismatch {
        expected_floor: u16,
        combat_intent_floor: u16,
    },
    CombatIntentEncounterMismatch {
        world_encounter_package_id: String,
        combat_intent_encounter_package_id: String,
    },
    FloorOneCombatIntentAlreadyAttached,
}

impl fmt::Display for GeneratedWorldError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidRegionSlot(slot) => {
                write!(
                    formatter,
                    "generated expedition region slot {slot} is outside 1..=25"
                )
            }
            Self::ArrivalNotFloor { area, tile } => {
                write!(formatter, "{area:?} arrival {tile:?} is not a floor tile")
            }
            Self::ObjectiveNotFloor { area, tile } => {
                write!(formatter, "{area:?} objective {tile:?} is not a floor tile")
            }
            Self::EncounterDungeonMismatch {
                world_region_slot,
                encounter_dungeon_slot,
            } => write!(
                formatter,
                "Floor 1 encounter dungeon slot {encounter_dungeon_slot} does not match generated world region slot {world_region_slot}"
            ),
            Self::EncounterFloorMismatch {
                expected_floor,
                encounter_floor,
            } => write!(
                formatter,
                "generated world expects encounter Floor {expected_floor}, found Floor {encounter_floor}"
            ),
            Self::FloorOneEncounterAlreadyAttached => {
                write!(
                    formatter,
                    "generated world already has a Floor 1 encounter attached"
                )
            }
            Self::PopulationRequiresEncounterPlan => write!(
                formatter,
                "Floor 1 population cannot attach until its authored encounter plan is attached"
            ),
            Self::CombatIntentRequiresEncounterPlan => write!(
                formatter,
                "Floor 1 combat intent cannot attach until its authored encounter plan is attached"
            ),
            Self::PopulationDungeonMismatch {
                world_region_slot,
                population_dungeon_slot,
            } => write!(
                formatter,
                "Floor 1 population dungeon slot {population_dungeon_slot} does not match generated world region slot {world_region_slot}"
            ),
            Self::PopulationFloorMismatch {
                expected_floor,
                population_floor,
            } => write!(
                formatter,
                "generated world expects population Floor {expected_floor}, found Floor {population_floor}"
            ),
            Self::PopulationEncounterMismatch {
                world_encounter_package_id,
                population_encounter_package_id,
            } => write!(
                formatter,
                "Floor 1 population package {population_encounter_package_id} does not match attached encounter package {world_encounter_package_id}"
            ),
            Self::FloorOnePopulationAlreadyAttached => {
                write!(
                    formatter,
                    "generated world already has a Floor 1 population attached"
                )
            }
            Self::CombatIntentDungeonMismatch {
                world_region_slot,
                combat_intent_dungeon_slot,
            } => write!(
                formatter,
                "Floor 1 combat-intent dungeon slot {combat_intent_dungeon_slot} does not match generated world region slot {world_region_slot}"
            ),
            Self::CombatIntentFloorMismatch {
                expected_floor,
                combat_intent_floor,
            } => write!(
                formatter,
                "generated world expects combat intent Floor {expected_floor}, found Floor {combat_intent_floor}"
            ),
            Self::CombatIntentEncounterMismatch {
                world_encounter_package_id,
                combat_intent_encounter_package_id,
            } => write!(
                formatter,
                "Floor 1 combat-intent package {combat_intent_encounter_package_id} does not match attached encounter package {world_encounter_package_id}"
            ),
            Self::FloorOneCombatIntentAlreadyAttached => write!(
                formatter,
                "generated world already has Floor 1 combat intent attached"
            ),
        }
    }
}

impl std::error::Error for GeneratedWorldError {}

/// Geometry and lineage for one generated town-to-dungeon expedition.
///
/// Floor 2 geometry is optional for hand-built legacy test worlds and is
/// installed by the generated-preview handoff for the playable expedition.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedExpeditionWorld {
    master_seed: MasterSeed,
    region_slot: u8,
    visual_requirement_id: String,
    lineage: ExpeditionGenerationLineage,
    overworld: ExpeditionAreaLayout,
    dungeon_floor_one: ExpeditionAreaLayout,
    dungeon_floor_two: ExpeditionAreaLayout,
    floor_two_enabled: bool,
    floor_one_encounter: Option<GeneratedDungeonEncounterPlan>,
    floor_one_population: Option<GeneratedFloorPopulation>,
    floor_one_combat_intent: Option<GeneratedDungeonCombatIntent>,
}

impl GeneratedExpeditionWorld {
    #[allow(clippy::too_many_arguments)]
    pub fn new(
        master_seed: MasterSeed,
        region_slot: u8,
        visual_requirement_id: String,
        lineage: ExpeditionGenerationLineage,
        overworld_tiles: TileGrid,
        town_arrival: TileCoord,
        dungeon_entry: TileCoord,
        dungeon_tiles: TileGrid,
        dungeon_arrival: TileCoord,
        descent: TileCoord,
    ) -> Result<Self, GeneratedWorldError> {
        if !(1..=25).contains(&region_slot) {
            return Err(GeneratedWorldError::InvalidRegionSlot(region_slot));
        }
        let overworld = validate_layout(
            ExpeditionArea::OverworldRoute,
            overworld_tiles,
            town_arrival,
            dungeon_entry,
        )?;
        let dungeon_floor_one = validate_layout(
            ExpeditionArea::DungeonFloorOne,
            dungeon_tiles,
            dungeon_arrival,
            descent,
        )?;
        Ok(Self {
            master_seed,
            region_slot,
            visual_requirement_id,
            lineage,
            overworld,
            dungeon_floor_two: dungeon_floor_one.clone(),
            dungeon_floor_one,
            floor_two_enabled: false,
            floor_one_encounter: None,
            floor_one_population: None,
            floor_one_combat_intent: None,
        })
    }

    #[must_use]
    pub const fn region_slot(&self) -> u8 {
        self.region_slot
    }

    #[must_use]
    pub const fn master_seed(&self) -> MasterSeed {
        self.master_seed
    }

    #[must_use]
    pub fn visual_requirement_id(&self) -> &str {
        &self.visual_requirement_id
    }

    #[must_use]
    pub const fn lineage(&self) -> &ExpeditionGenerationLineage {
        &self.lineage
    }

    #[must_use]
    pub const fn area(&self, area: ExpeditionArea) -> &ExpeditionAreaLayout {
        match area {
            ExpeditionArea::OverworldRoute => &self.overworld,
            ExpeditionArea::DungeonFloorOne => &self.dungeon_floor_one,
            ExpeditionArea::DungeonFloorTwo => &self.dungeon_floor_two,
        }
    }

    /// Installs the optional second-floor geometry generated for the current
    /// expedition. Worlds assembled by older callers keep Floor 1 as the
    /// fallback so their existing session behavior remains unchanged.
    pub fn with_floor_two_layout(
        mut self,
        dungeon_tiles: TileGrid,
        dungeon_arrival: TileCoord,
        descent: TileCoord,
    ) -> Result<Self, GeneratedWorldError> {
        self.dungeon_floor_two = validate_layout(
            ExpeditionArea::DungeonFloorTwo,
            dungeon_tiles,
            dungeon_arrival,
            descent,
        )?;
        self.floor_two_enabled = true;
        Ok(self)
    }

    #[must_use]
    pub const fn has_floor_two(&self) -> bool {
        self.floor_two_enabled
    }

    #[must_use]
    pub const fn floor_two_layout(&self) -> Option<&ExpeditionAreaLayout> {
        if self.floor_two_enabled {
            Some(&self.dungeon_floor_two)
        } else {
            None
        }
    }

    /// Attaches the exactly matched Floor 1 authored encounter plan to this
    /// immutable world handoff. It remains a selection plan, not spawned actor
    /// or item-instance state.
    pub fn with_floor_one_encounter(
        mut self,
        encounter: GeneratedDungeonEncounterPlan,
    ) -> Result<Self, GeneratedWorldError> {
        if self.floor_one_encounter.is_some() {
            return Err(GeneratedWorldError::FloorOneEncounterAlreadyAttached);
        }
        if encounter.dungeon_slot() != self.region_slot {
            return Err(GeneratedWorldError::EncounterDungeonMismatch {
                world_region_slot: self.region_slot,
                encounter_dungeon_slot: encounter.dungeon_slot(),
            });
        }
        if encounter.floor_number() != 1 {
            return Err(GeneratedWorldError::EncounterFloorMismatch {
                expected_floor: 1,
                encounter_floor: encounter.floor_number(),
            });
        }
        self.floor_one_encounter = Some(encounter);
        Ok(self)
    }

    #[must_use]
    pub const fn floor_one_encounter(&self) -> Option<&GeneratedDungeonEncounterPlan> {
        self.floor_one_encounter.as_ref()
    }

    /// Attaches placements only when they describe this world's exact attached
    /// Floor 1 encounter plan. The result is immutable floor data, not a
    /// mutable actor roster or a combat state.
    pub fn with_floor_one_population(
        mut self,
        population: GeneratedFloorPopulation,
    ) -> Result<Self, GeneratedWorldError> {
        let Some(encounter) = self.floor_one_encounter.as_ref() else {
            return Err(GeneratedWorldError::PopulationRequiresEncounterPlan);
        };
        if self.floor_one_population.is_some() {
            return Err(GeneratedWorldError::FloorOnePopulationAlreadyAttached);
        }
        if population.dungeon_slot() != self.region_slot {
            return Err(GeneratedWorldError::PopulationDungeonMismatch {
                world_region_slot: self.region_slot,
                population_dungeon_slot: population.dungeon_slot(),
            });
        }
        if population.floor_number() != 1 {
            return Err(GeneratedWorldError::PopulationFloorMismatch {
                expected_floor: 1,
                population_floor: population.floor_number(),
            });
        }
        if population.encounter_package_id() != encounter.encounter_package_id() {
            return Err(GeneratedWorldError::PopulationEncounterMismatch {
                world_encounter_package_id: encounter.encounter_package_id().to_owned(),
                population_encounter_package_id: population.encounter_package_id().to_owned(),
            });
        }
        self.floor_one_population = Some(population);
        Ok(self)
    }

    /// Read-only immutable Floor 1 population, when composition attached one.
    #[must_use]
    pub const fn floor_one_population(&self) -> Option<&GeneratedFloorPopulation> {
        self.floor_one_population.as_ref()
    }

    /// Attaches authored behavior and difficulty intent only when it describes
    /// this world's exact Floor 1 encounter. It remains data for a future
    /// actor/combat layer, never mutable combat state.
    pub fn with_floor_one_combat_intent(
        mut self,
        combat_intent: GeneratedDungeonCombatIntent,
    ) -> Result<Self, GeneratedWorldError> {
        let Some(encounter) = self.floor_one_encounter.as_ref() else {
            return Err(GeneratedWorldError::CombatIntentRequiresEncounterPlan);
        };
        if self.floor_one_combat_intent.is_some() {
            return Err(GeneratedWorldError::FloorOneCombatIntentAlreadyAttached);
        }
        if combat_intent.dungeon_slot() != self.region_slot {
            return Err(GeneratedWorldError::CombatIntentDungeonMismatch {
                world_region_slot: self.region_slot,
                combat_intent_dungeon_slot: combat_intent.dungeon_slot(),
            });
        }
        if combat_intent.floor_number() != 1 {
            return Err(GeneratedWorldError::CombatIntentFloorMismatch {
                expected_floor: 1,
                combat_intent_floor: combat_intent.floor_number(),
            });
        }
        if combat_intent.encounter_package_id() != encounter.encounter_package_id() {
            return Err(GeneratedWorldError::CombatIntentEncounterMismatch {
                world_encounter_package_id: encounter.encounter_package_id().to_owned(),
                combat_intent_encounter_package_id: combat_intent.encounter_package_id().to_owned(),
            });
        }
        self.floor_one_combat_intent = Some(combat_intent);
        Ok(self)
    }

    /// Read-only immutable behavior/difficulty intent for Floor 1, when the
    /// composition layer attached one.
    #[must_use]
    pub const fn floor_one_combat_intent(&self) -> Option<&GeneratedDungeonCombatIntent> {
        self.floor_one_combat_intent.as_ref()
    }
}

fn validate_layout(
    area: ExpeditionArea,
    tiles: TileGrid,
    arrival: TileCoord,
    objective: TileCoord,
) -> Result<ExpeditionAreaLayout, GeneratedWorldError> {
    if tiles.tile_kind(arrival) != Some(TileKind::Floor) {
        return Err(GeneratedWorldError::ArrivalNotFloor {
            area,
            tile: arrival,
        });
    }
    if tiles.tile_kind(objective) != Some(TileKind::Floor) {
        return Err(GeneratedWorldError::ObjectiveNotFloor {
            area,
            tile: objective,
        });
    }
    Ok(ExpeditionAreaLayout {
        tiles,
        arrival,
        objective,
    })
}

#[cfg(test)]
mod tests {
    use super::{
        ExpeditionArea, ExpeditionGenerationLineage, GeneratedExpeditionWorld, GeneratedWorldError,
    };
    use crate::{
        generation::master_seed::MasterSeed,
        world::{
            coordinates::TileCoord,
            tiles::{TileGrid, TileKind},
        },
    };

    fn lineage() -> ExpeditionGenerationLineage {
        ExpeditionGenerationLineage::new(
            "content-v1".to_owned(),
            "slice-v1".to_owned(),
            "expedition-v1".to_owned(),
            "dungeon-v1".to_owned(),
        )
    }

    #[test]
    fn world_handoff_rejects_invalid_region_and_non_floor_anchors() {
        let floor_grid = TileGrid::filled(4, 4, TileKind::Floor).expect("small valid grid");
        let invalid_slot = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x20; 32]),
            0,
            "visual-v1".to_owned(),
            lineage(),
            floor_grid.clone(),
            TileCoord::new(1, 1),
            TileCoord::new(2, 2),
            floor_grid,
            TileCoord::new(1, 1),
            TileCoord::new(2, 2),
        );
        assert_eq!(invalid_slot, Err(GeneratedWorldError::InvalidRegionSlot(0)));

        let wall_grid = TileGrid::filled(4, 4, TileKind::Wall).expect("small valid grid");
        let invalid_anchor = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x20; 32]),
            1,
            "visual-v1".to_owned(),
            lineage(),
            wall_grid.clone(),
            TileCoord::new(1, 1),
            TileCoord::new(2, 2),
            wall_grid,
            TileCoord::new(1, 1),
            TileCoord::new(2, 2),
        );
        assert_eq!(
            invalid_anchor,
            Err(GeneratedWorldError::ArrivalNotFloor {
                area: ExpeditionArea::OverworldRoute,
                tile: TileCoord::new(1, 1),
            })
        );
    }
}
