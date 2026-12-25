//! Deterministic placement of authored encounter bindings on a generated floor.
//!
//! This owner turns the immutable enemy bindings in a `GeneratedDungeonEncounterPlan`
//! into immutable, reachable floor-placement descriptors. It does not create
//! mutable runtime actors, collision, AI, attacks, health, drops, or assets.

use std::{
    collections::{BTreeSet, VecDeque},
    error::Error,
    fmt,
};

use crate::{
    generation::{
        deterministic_rng::DeterministicRngError,
        dungeons::encounters::GeneratedDungeonEncounterPlan,
        master_seed::MasterSeed,
        rng_streams::{NamedStream, NamedStreamError, StreamDomain, derive_rng},
        stream_derivation::StreamIdentityPart::{Number, Text},
    },
    world::{
        coordinates::TileCoord,
        tiles::{TileGrid, TileKind},
    },
};

/// Frozen version of deterministic authored encounter population placement.
pub const VALDOTH_FLOOR_POPULATION_VERSION: &str = "valdoth-floor-population-v5";

/// A small protected radius around the entry and descent anchors.
///
/// This placement-only boundary reserves visible room around the handoff
/// anchors; it does not assert a future actor collision size or combat range.
const ANCHOR_RESERVATION_MANHATTAN_TILES: u64 = 6;

/// One immutable authored enemy binding placed on a semantic floor tile.
///
/// `placement_index` is stable only inside this generated population. It is
/// neither a runtime actor ID nor a persistent identity.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedEncounterPlacement {
    placement_index: u16,
    tile: TileCoord,
    enemy_family_ref: String,
    enemy_archetype_id: String,
    role: String,
    behavior_refs: Vec<String>,
    presentation_requirement_ids: Vec<String>,
}

impl GeneratedEncounterPlacement {
    #[must_use]
    pub const fn placement_index(&self) -> u16 {
        self.placement_index
    }

    #[must_use]
    pub const fn tile(&self) -> TileCoord {
        self.tile
    }

    #[must_use]
    pub fn enemy_family_ref(&self) -> &str {
        &self.enemy_family_ref
    }

    #[must_use]
    pub fn enemy_archetype_id(&self) -> &str {
        &self.enemy_archetype_id
    }

    #[must_use]
    pub fn role(&self) -> &str {
        &self.role
    }

    #[must_use]
    pub fn behavior_refs(&self) -> &[String] {
        &self.behavior_refs
    }

    #[must_use]
    pub fn presentation_requirement_ids(&self) -> &[String] {
        &self.presentation_requirement_ids
    }
}

/// Immutable authored encounter placements for one exact dungeon floor.
///
/// The population is a validated generation handoff. It is not active actor
/// state and has no despawn, combat, loot, persistence, or presentation-asset
/// behavior.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedFloorPopulation {
    generator_version: String,
    dungeon_slot: u8,
    floor_number: u16,
    encounter_package_id: String,
    placements: Vec<GeneratedEncounterPlacement>,
}

impl GeneratedFloorPopulation {
    #[must_use]
    pub fn generator_version(&self) -> &str {
        &self.generator_version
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
    pub fn placements(&self) -> &[GeneratedEncounterPlacement] {
        &self.placements
    }
}

/// Failure while placing an immutable authored encounter plan on a floor.
#[derive(Debug)]
pub enum ValdothFloorPopulationError {
    UnsupportedFloor(u16),
    AnchorNotFloor {
        anchor: &'static str,
        tile: TileCoord,
    },
    AnchorPathMissing {
        entrance: TileCoord,
        descent: TileCoord,
    },
    TooManyPlacements(usize),
    InsufficientEligibleTiles {
        required: usize,
        available: usize,
    },
    Stream(NamedStreamError),
    Random(DeterministicRngError),
}

impl fmt::Display for ValdothFloorPopulationError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::UnsupportedFloor(floor_number) => write!(
                formatter,
                "generated floor population currently supports Floor 1, received Floor {floor_number}"
            ),
            Self::AnchorNotFloor { anchor, tile } => {
                write!(formatter, "{anchor} anchor {tile:?} is not a floor tile")
            }
            Self::AnchorPathMissing { entrance, descent } => write!(
                formatter,
                "no player-clearance route exists from entrance {entrance:?} to descent {descent:?}"
            ),
            Self::TooManyPlacements(count) => write!(
                formatter,
                "encounter plan has {count} bindings, exceeding the stable u16 placement-index range"
            ),
            Self::InsufficientEligibleTiles {
                required,
                available,
            } => write!(
                formatter,
                "encounter needs {required} reserved, reachable floor tiles but only {available} are eligible"
            ),
            Self::Stream(source) => {
                write!(
                    formatter,
                    "could not derive floor population stream: {source}"
                )
            }
            Self::Random(source) => {
                write!(formatter, "could not place encounter bindings: {source}")
            }
        }
    }
}

impl Error for ValdothFloorPopulationError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::Stream(source) => Some(source),
            Self::Random(source) => Some(source),
            _ => None,
        }
    }
}

impl From<NamedStreamError> for ValdothFloorPopulationError {
    fn from(error: NamedStreamError) -> Self {
        Self::Stream(error)
    }
}

impl From<DeterministicRngError> for ValdothFloorPopulationError {
    fn from(error: DeterministicRngError) -> Self {
        Self::Random(error)
    }
}

/// Places each selected authored enemy binding exactly once on a linked floor.
#[derive(Default)]
pub struct ValdothFloorPopulationGenerator;

impl ValdothFloorPopulationGenerator {
    /// Generates a deterministic, immutable Floor 1 population.
    ///
    /// Candidate tiles are floor tiles reachable from the entrance. Both the
    /// entrance and descent retain a fixed Manhattan reservation, and one
    /// canonical player-clearance route from entrance to descent is reserved
    /// so future solid actor materialization cannot occupy the required
    /// traversal path. The descriptor itself still does not make those tiles
    /// blocked.
    pub fn generate(
        &self,
        master_seed: MasterSeed,
        tiles: &TileGrid,
        entrance: TileCoord,
        descent: TileCoord,
        encounter: &GeneratedDungeonEncounterPlan,
    ) -> Result<GeneratedFloorPopulation, ValdothFloorPopulationError> {
        if encounter.floor_number() != 1 {
            return Err(ValdothFloorPopulationError::UnsupportedFloor(
                encounter.floor_number(),
            ));
        }
        validate_floor_anchor(tiles, "entrance", entrance)?;
        validate_floor_anchor(tiles, "descent", descent)?;
        if encounter.enemies().len() > usize::from(u16::MAX) {
            return Err(ValdothFloorPopulationError::TooManyPlacements(
                encounter.enemies().len(),
            ));
        }

        let identity = [
            Text("valdoth"),
            Text("floor_population"),
            Number(u64::from(encounter.dungeon_slot())),
            Number(u64::from(encounter.floor_number())),
            Text(encounter.encounter_package_id()),
        ];
        let mut stream = derive_rng(
            master_seed,
            NamedStream::new(
                StreamDomain::Custom("dungeon.floor_population"),
                VALDOTH_FLOOR_POPULATION_VERSION,
                &identity,
            ),
        )?;
        let reserved_route = player_clearance_path(tiles, entrance, descent)
            .ok_or(ValdothFloorPopulationError::AnchorPathMissing { entrance, descent })?;
        let mut candidates = reachable_floor_tiles(tiles, entrance)
            .into_iter()
            .filter(|tile| anchor_distance(*tile, entrance) >= ANCHOR_RESERVATION_MANHATTAN_TILES)
            .filter(|tile| anchor_distance(*tile, descent) >= ANCHOR_RESERVATION_MANHATTAN_TILES)
            .filter(|tile| !reserved_route.contains(tile))
            .collect::<Vec<_>>();
        if candidates.len() < encounter.enemies().len() {
            return Err(ValdothFloorPopulationError::InsufficientEligibleTiles {
                required: encounter.enemies().len(),
                available: candidates.len(),
            });
        }
        stream.shuffle(&mut candidates)?;
        // Keep the authored clearance ring, but stage only the first encounter
        // at the nearest eligible tile so a playable combat slice actually
        // shows an enemy in the arrival room. The remaining bindings retain
        // their seeded spread instead of clustering every enemy at the door.
        // Ties for the nearest tile retain the seeded shuffle order.
        if let Some((nearest_index, _)) = candidates
            .iter()
            .enumerate()
            .min_by_key(|(_, tile)| anchor_distance(**tile, entrance))
        {
            candidates.swap(0, nearest_index);
        }
        // Give the next binding a deterministic little bit of breathing room
        // when the floor has an eligible tile beyond the arrival room. This
        // preserves a readable first enemy without stacking every authored
        // binding on the same approach, while still leaving the rest in their
        // seeded order.
        if candidates.len() > 1 {
            if let Some((spread_offset, _)) = candidates[1..]
                .iter()
                .enumerate()
                .filter(|(_, tile)| anchor_distance(**tile, entrance) > 8)
                .min_by_key(|(_, tile)| anchor_distance(**tile, entrance))
            {
                candidates.swap(1, spread_offset + 1);
            }
        }

        let placements = encounter
            .enemies()
            .iter()
            .zip(candidates)
            .enumerate()
            .map(|(index, (enemy, tile))| GeneratedEncounterPlacement {
                placement_index: u16::try_from(index + 1)
                    .expect("checked encounter bindings fit the u16 placement-index range"),
                tile,
                enemy_family_ref: enemy.family_ref().to_owned(),
                enemy_archetype_id: enemy.archetype_id().to_owned(),
                role: enemy.role().to_owned(),
                behavior_refs: enemy.behavior_refs().to_vec(),
                presentation_requirement_ids: enemy.presentation_requirement_ids().to_vec(),
            })
            .collect();

        Ok(GeneratedFloorPopulation {
            generator_version: VALDOTH_FLOOR_POPULATION_VERSION.to_owned(),
            dungeon_slot: encounter.dungeon_slot(),
            floor_number: encounter.floor_number(),
            encounter_package_id: encounter.encounter_package_id().to_owned(),
            placements,
        })
    }
}

fn validate_floor_anchor(
    tiles: &TileGrid,
    anchor: &'static str,
    tile: TileCoord,
) -> Result<(), ValdothFloorPopulationError> {
    if tiles.tile_kind(tile) == Some(TileKind::Floor) {
        Ok(())
    } else {
        Err(ValdothFloorPopulationError::AnchorNotFloor { anchor, tile })
    }
}

fn reachable_floor_tiles(tiles: &TileGrid, entrance: TileCoord) -> Vec<TileCoord> {
    let mut frontier = VecDeque::from([entrance]);
    let mut visited = BTreeSet::new();
    while let Some(tile) = frontier.pop_front() {
        if tiles.tile_kind(tile) != Some(TileKind::Floor) || !visited.insert(tile) {
            continue;
        }
        for (delta_x, delta_y) in [(0, -1), (-1, 0), (1, 0), (0, 1)] {
            frontier.push_back(TileCoord::new(tile.x() + delta_x, tile.y() + delta_y));
        }
    }
    visited.into_iter().collect()
}

fn player_clearance_path(
    tiles: &TileGrid,
    entrance: TileCoord,
    descent: TileCoord,
) -> Option<BTreeSet<TileCoord>> {
    let width = usize::try_from(tiles.width_tiles()).ok()?;
    let height = usize::try_from(tiles.height_tiles()).ok()?;
    let mut visited = vec![false; width.checked_mul(height)?];
    let mut parent = vec![None; visited.len()];
    let mut frontier = VecDeque::from([entrance]);
    while let Some(tile) = frontier.pop_front() {
        let index = tile_index(tiles, tile)?;
        if visited[index] {
            continue;
        }
        visited[index] = true;
        if tile == descent {
            let mut path = BTreeSet::from([descent]);
            let mut current = descent;
            while current != entrance {
                current = parent[tile_index(tiles, current)?]?;
                path.insert(current);
            }
            return Some(path);
        }
        for (delta_x, delta_y) in [(1, 0), (0, 1), (-1, 0), (0, -1)] {
            let next = TileCoord::new(tile.x() + delta_x, tile.y() + delta_y);
            if !has_player_clearance(tiles, next) {
                continue;
            }
            let next_index = tile_index(tiles, next)?;
            if parent[next_index].is_none() && next != entrance {
                parent[next_index] = Some(tile);
            }
            frontier.push_back(next);
        }
    }
    None
}

fn tile_index(tiles: &TileGrid, tile: TileCoord) -> Option<usize> {
    if tile.x() < 0
        || tile.y() < 0
        || tile.x() >= tiles.width_tiles()
        || tile.y() >= tiles.height_tiles()
    {
        return None;
    }
    Some(
        usize::try_from(tile.y()).ok()? * usize::try_from(tiles.width_tiles()).ok()?
            + usize::try_from(tile.x()).ok()?,
    )
}

fn has_player_clearance(tiles: &TileGrid, tile: TileCoord) -> bool {
    (-1..=1).all(|offset_y| {
        (-1..=1).all(|offset_x| {
            tiles.tile_kind(TileCoord::new(tile.x() + offset_x, tile.y() + offset_y))
                == Some(TileKind::Floor)
        })
    })
}

fn anchor_distance(left: TileCoord, right: TileCoord) -> u64 {
    i64::from(left.x()).abs_diff(i64::from(right.x()))
        + i64::from(left.y()).abs_diff(i64::from(right.y()))
}
