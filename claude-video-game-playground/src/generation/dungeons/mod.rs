//! Deterministic dungeon-floor geometry for the generated-expedition preview.
//!
//! This root is deliberately a small, validated floor-layout test. Its
//! `encounters` child selects immutable authored encounter plans and the
//! `encounter_population` child places their bindings as inert floor
//! descriptors. Neither owner creates persistent rooms, mutable runtime
//! actors, item instances, combat, assets, or gameplay transitions.

pub mod encounter_population;
pub mod encounters;

use std::{collections::VecDeque, error::Error, fmt};

use crate::{
    generation::{
        deterministic_rng::DeterministicRngError,
        master_seed::MasterSeed,
        rng_streams::{NamedStream, NamedStreamError, StreamDomain, derive_rng},
        stream_derivation::StreamIdentityPart::{Number, Text},
    },
    world::{
        coordinates::TileCoord,
        tiles::{TileGrid, TileGridError, TileKind},
    },
};

/// Frozen generator version for the bounded dungeon preview layouts.
pub const VALDOTH_DUNGEON_PREVIEW_VERSION: &str = "valdoth-dungeon-preview-v2";
/// The accepted dungeon-floor width used by this preview.
pub const FIRST_FLOOR_WIDTH_TILES: i32 = 80;
/// The accepted dungeon-floor height used by this preview.
pub const FIRST_FLOOR_HEIGHT_TILES: i32 = 80;

/// A deterministic, semantic dungeon floor linked to one Great Wound.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedDungeonFloor {
    region_slot: u8,
    floor_number: u16,
    visual_requirement_id: String,
    tiles: TileGrid,
    entrance: TileCoord,
    descent: TileCoord,
}

impl GeneratedDungeonFloor {
    #[must_use]
    pub const fn region_slot(&self) -> u8 {
        self.region_slot
    }

    #[must_use]
    pub const fn floor_number(&self) -> u16 {
        self.floor_number
    }

    /// Stable Pass 08 presentation requirement selected for this floor's Wound.
    #[must_use]
    pub fn visual_requirement_id(&self) -> &str {
        &self.visual_requirement_id
    }

    #[must_use]
    pub const fn entrance(&self) -> TileCoord {
        self.entrance
    }

    #[must_use]
    pub const fn descent(&self) -> TileCoord {
        self.descent
    }

    #[must_use]
    pub const fn tiles(&self) -> &TileGrid {
        &self.tiles
    }

    /// Moves only the semantic layout out of a generated floor for the runtime
    /// world handoff. The caller keeps any gameplay/session policy separate.
    #[must_use]
    pub fn into_layout(self) -> (TileGrid, TileCoord, TileCoord) {
        (self.tiles, self.entrance, self.descent)
    }

    /// Verifies the preview's entrance-to-descent walkable path without making
    /// a gameplay or persistence claim.
    #[must_use]
    pub fn has_walkable_path(&self) -> bool {
        has_walkable_path(&self.tiles, self.entrance, self.descent)
    }
}

/// Failure while generating bounded preview geometry.
#[derive(Debug)]
pub enum DungeonPreviewError {
    InvalidRegionSlot(u8),
    TileGrid(TileGridError),
    Stream(NamedStreamError),
    Random(DeterministicRngError),
}

impl fmt::Display for DungeonPreviewError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidRegionSlot(slot) => {
                write!(
                    formatter,
                    "dungeon preview region slot {slot} is outside 1..=25"
                )
            }
            Self::TileGrid(error) => write!(
                formatter,
                "could not allocate dungeon preview grid: {error}"
            ),
            Self::Stream(error) => write!(
                formatter,
                "could not derive dungeon preview stream: {error}"
            ),
            Self::Random(error) => write!(
                formatter,
                "could not sample dungeon preview layout: {error}"
            ),
        }
    }
}

impl Error for DungeonPreviewError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::TileGrid(error) => Some(error),
            Self::Stream(error) => Some(error),
            Self::Random(error) => Some(error),
            Self::InvalidRegionSlot(_) => None,
        }
    }
}

impl From<TileGridError> for DungeonPreviewError {
    fn from(error: TileGridError) -> Self {
        Self::TileGrid(error)
    }
}

impl From<NamedStreamError> for DungeonPreviewError {
    fn from(error: NamedStreamError) -> Self {
        Self::Stream(error)
    }
}

impl From<DeterministicRngError> for DungeonPreviewError {
    fn from(error: DeterministicRngError) -> Self {
        Self::Random(error)
    }
}

/// Generates the first semantic floor for a matched Valdoth Great Wound.
#[derive(Default)]
pub struct ValdothDungeonPreviewGenerator;

impl ValdothDungeonPreviewGenerator {
    pub fn generate_first_floor(
        &self,
        master_seed: MasterSeed,
        region_slot: u8,
        visual_requirement_id: String,
    ) -> Result<GeneratedDungeonFloor, DungeonPreviewError> {
        self.generate_floor(master_seed, region_slot, 1, visual_requirement_id)
    }

    /// Generates a deterministic floor in the bounded expedition dungeon.
    /// Floor 1 retains its original stream identity for save and replay
    /// compatibility; later floors derive an independent stream from their
    /// floor number.
    pub fn generate_floor(
        &self,
        master_seed: MasterSeed,
        region_slot: u8,
        floor_number: u16,
        visual_requirement_id: String,
    ) -> Result<GeneratedDungeonFloor, DungeonPreviewError> {
        if !(1..=25).contains(&region_slot) {
            return Err(DungeonPreviewError::InvalidRegionSlot(region_slot));
        }
        if floor_number == 0 {
            return Err(DungeonPreviewError::InvalidRegionSlot(region_slot));
        }

        let identity = if floor_number == 1 {
            vec![
                Text("valdoth"),
                Text("first_floor"),
                Number(u64::from(region_slot)),
            ]
        } else {
            vec![
                Text("valdoth"),
                Text("dungeon_floor"),
                Number(u64::from(floor_number)),
                Number(u64::from(region_slot)),
            ]
        };
        let mut room_stream = derive_rng(
            master_seed,
            NamedStream::new(
                StreamDomain::DungeonRooms,
                VALDOTH_DUNGEON_PREVIEW_VERSION,
                &identity,
            ),
        )?;
        let mut corridor_stream = derive_rng(
            master_seed,
            NamedStream::new(
                StreamDomain::DungeonCorridors,
                VALDOTH_DUNGEON_PREVIEW_VERSION,
                &identity,
            ),
        )?;

        let mut tiles = TileGrid::filled(
            FIRST_FLOOR_WIDTH_TILES,
            FIRST_FLOOR_HEIGHT_TILES,
            TileKind::Wall,
        )?;
        let anchors = [(8, 8), (24, 21), (45, 14), (57, 39), (70, 68)];
        let mut rooms = Vec::with_capacity(anchors.len());
        for (anchor_x, anchor_y) in anchors {
            let width = 8 + sample_i32(&mut room_stream, 5)?;
            let height = 8 + sample_i32(&mut room_stream, 5)?;
            let offset_x = sample_i32(&mut room_stream, 5)? - 2;
            let offset_y = sample_i32(&mut room_stream, 5)? - 2;
            let room = Room::centered(anchor_x + offset_x, anchor_y + offset_y, width, height);
            carve_room(&mut tiles, room);
            rooms.push(room);
        }

        for rooms in rooms.windows(2) {
            carve_corridor(
                &mut tiles,
                rooms[0].center(),
                rooms[1].center(),
                sample_i32(&mut corridor_stream, 2)? == 0,
            );
        }

        let entrance = rooms[0].center();
        let descent = rooms
            .last()
            .expect("fixed dungeon preview always creates rooms")
            .center();
        debug_assert!(has_walkable_path(&tiles, entrance, descent));

        Ok(GeneratedDungeonFloor {
            region_slot,
            floor_number,
            visual_requirement_id,
            tiles,
            entrance,
            descent,
        })
    }
}

#[derive(Clone, Copy)]
struct Room {
    x: i32,
    y: i32,
    width: i32,
    height: i32,
}

impl Room {
    fn centered(center_x: i32, center_y: i32, width: i32, height: i32) -> Self {
        let x = (center_x - width / 2).clamp(1, FIRST_FLOOR_WIDTH_TILES - width - 2);
        let y = (center_y - height / 2).clamp(1, FIRST_FLOOR_HEIGHT_TILES - height - 2);
        Self {
            x,
            y,
            width,
            height,
        }
    }

    const fn center(self) -> TileCoord {
        TileCoord::new(self.x + self.width / 2, self.y + self.height / 2)
    }
}

fn sample_i32(
    stream: &mut crate::generation::deterministic_rng::Xoshiro256PlusPlus,
    exclusive_upper_bound: u64,
) -> Result<i32, DungeonPreviewError> {
    Ok(stream.next_bounded_u64(exclusive_upper_bound)? as i32)
}

fn carve_room(tiles: &mut TileGrid, room: Room) {
    for y in room.y..room.y + room.height {
        for x in room.x..room.x + room.width {
            let replaced = tiles.set_tile_kind(TileCoord::new(x, y), TileKind::Floor);
            debug_assert!(replaced);
        }
    }
}

fn carve_corridor(tiles: &mut TileGrid, from: TileCoord, to: TileCoord, horizontal_first: bool) {
    if horizontal_first {
        carve_horizontal(tiles, from.x(), to.x(), from.y());
        carve_vertical(tiles, from.y(), to.y(), to.x());
    } else {
        carve_vertical(tiles, from.y(), to.y(), from.x());
        carve_horizontal(tiles, from.x(), to.x(), to.y());
    }
}

fn carve_horizontal(tiles: &mut TileGrid, from_x: i32, to_x: i32, y: i32) {
    for x in from_x.min(to_x)..=from_x.max(to_x) {
        for offset in -2..=2 {
            carve_floor(tiles, TileCoord::new(x, y + offset));
        }
    }
}

fn carve_vertical(tiles: &mut TileGrid, from_y: i32, to_y: i32, x: i32) {
    for y in from_y.min(to_y)..=from_y.max(to_y) {
        for offset in -2..=2 {
            carve_floor(tiles, TileCoord::new(x + offset, y));
        }
    }
}

fn carve_floor(tiles: &mut TileGrid, tile: TileCoord) {
    let replaced = tiles.set_tile_kind(tile, TileKind::Floor);
    debug_assert!(replaced);
}

fn has_walkable_path(tiles: &TileGrid, start: TileCoord, goal: TileCoord) -> bool {
    if tiles.tile_kind(start) != Some(TileKind::Floor)
        || tiles.tile_kind(goal) != Some(TileKind::Floor)
    {
        return false;
    }
    let width = tiles.width_tiles() as usize;
    let height = tiles.height_tiles() as usize;
    let mut visited = vec![false; width * height];
    let mut frontier = VecDeque::from([start]);
    while let Some(tile) = frontier.pop_front() {
        if tile == goal {
            return true;
        }
        let index = tile.y() as usize * width + tile.x() as usize;
        if visited[index] {
            continue;
        }
        visited[index] = true;
        for (delta_x, delta_y) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let next = TileCoord::new(tile.x() + delta_x, tile.y() + delta_y);
            if next.x() >= 0
                && next.y() >= 0
                && next.x() < width as i32
                && next.y() < height as i32
                && tiles.tile_kind(next) == Some(TileKind::Floor)
            {
                frontier.push_back(next);
            }
        }
    }
    false
}

#[cfg(test)]
mod tests {
    use super::{
        FIRST_FLOOR_HEIGHT_TILES, FIRST_FLOOR_WIDTH_TILES, ValdothDungeonPreviewGenerator,
    };
    use crate::generation::master_seed::MasterSeed;

    #[test]
    fn first_floor_uses_accepted_dimensions_and_connects_its_anchors() {
        let floor = ValdothDungeonPreviewGenerator
            .generate_first_floor(
                MasterSeed::from_bytes([0x19; 32]),
                1,
                "presentation.wound.d01.environment_material.01_slag_ceramic".to_owned(),
            )
            .unwrap();

        assert_eq!(floor.tiles().width_tiles(), FIRST_FLOOR_WIDTH_TILES);
        assert_eq!(floor.tiles().height_tiles(), FIRST_FLOOR_HEIGHT_TILES);
        assert!(floor.has_walkable_path());
    }

    #[test]
    fn second_floor_uses_an_independent_deterministic_stream() {
        let generator = ValdothDungeonPreviewGenerator;
        let first = generator
            .generate_floor(
                MasterSeed::from_bytes([0x19; 32]),
                1,
                2,
                "visual".to_owned(),
            )
            .unwrap();
        let repeat = generator
            .generate_floor(
                MasterSeed::from_bytes([0x19; 32]),
                1,
                2,
                "visual".to_owned(),
            )
            .unwrap();

        assert_eq!(first.floor_number(), 2);
        assert_eq!(first, repeat);
        assert!(first.has_walkable_path());
    }
}
