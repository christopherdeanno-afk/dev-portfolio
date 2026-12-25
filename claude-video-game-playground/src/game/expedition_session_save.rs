//! Versioned DTO for saving and loading a generated expedition session.
//!
//! The DTO stores a world identity (`MasterSeed`, region slot, content/generator
//! lineage, and visual requirement) plus transient session state. It is encoded
//! to a canonical, bounded binary form that fits in one `SaveChunk`. V2 carries
//! the player's one-slot authored reward inventory and retains v1 decode support.
//! It does not
//! persist the full tile grid, authored encounter plans, or floor combat intent;
//! the load path regenerates the matching `GeneratedExpeditionWorld` (including
//! the Floor 1 combat intent and deterministic second-floor geometry) from the
//! saved identity and validates it before reconstituting the session.

use std::{collections::BTreeSet, fmt};

use crate::{
    game::{
        entities::lifecycle::LocalEntityRoster,
        entities::{core::LocalEntityId, lifecycle::LocalEntity},
        expedition_session::{
            ExpeditionSessionError, ExpeditionSessionPhase, GeneratedExpeditionActorState,
            GeneratedExpeditionSession,
        },
        inventory::ExpeditionInventory,
        player::{
            abilities::MeleeAttackState,
            health::Health,
            movement::{Facing, PlayerState},
        },
    },
    generation::{
        dungeons::{
            encounter_population::ValdothFloorPopulationGenerator,
            encounters::{
                ValdothDungeonEncounterPlanGenerator, ValdothEncounterCatalog,
                combat_intent::ValdothDungeonCombatIntentGenerator,
            },
        },
        master_seed::{MASTER_SEED_BYTES, MasterSeed},
        overworld::{ValdothExpeditionPreviewGenerator, ValdothPass08Catalog},
    },
    save::{
        atomic_write::{CommitReceipt, SaveRepository, SaveStorageError},
        manifest::{SaveChunk, SaveManifest, SaveManifestError, SaveVersionSet},
        recovery::RecoveryOutcome,
    },
    world::{
        coordinates::{TileCoord, WorldPos},
        tiles::TileKind,
        world_state::{ExpeditionArea, ExpeditionGenerationLineage, GeneratedExpeditionWorld},
    },
};

/// Historical expedition-session save format retained for migration reads.
pub const EXPEDITION_SESSION_SAVE_V1: u16 = 1;
/// Current expedition-session save format. It adds the authored reward carried
/// in the player's one-slot inventory while retaining v1 decode support.
pub const EXPEDITION_SESSION_SAVE_V2: u16 = 2;

const MAGIC: &[u8; 8] = b"EXSVSAVE";
const FORMAT_VERSION_SIZE: usize = 2;
const STRING_LENGTH_MAX: usize = u32::MAX as usize;
const MAX_SAVED_ACTORS: u32 = 1024;
const ACTOR_ENCODED_BYTES: usize = 43;

/// Errors while encoding, decoding, reconstituting, or persisting an expedition session save.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum ExpeditionSessionSaveError {
    InvalidMagic,
    UnexpectedEnd,
    InvalidUtf8 { field: &'static str },
    MetadataTooLong { field: &'static str, length: usize },
    StringTooLong { field: &'static str, length: usize },
    FutureVersion { found: u16 },
    TrailingBytes,
    InvalidPhase(u8),
    InvalidFacing(u8),
    InvalidHealth,
    WorldIdentityMismatch,
    MissingFloorOnePopulation,
    ActorPlacementNotFound(u16),
    ActorIdZero,
    DuplicateActorId(u32),
    DuplicateActorPlacement(u16),
    InvalidActorCount(u32),
    InvalidState(&'static str),
    ExpeditionSession(ExpeditionSessionError),
    SaveManifest(SaveManifestError),
    SaveStorage(String),
    NoSave,
    MissingSaveChunk,
    GameBuildMismatch { expected: String, found: String },
    Generation(String),
}

impl fmt::Display for ExpeditionSessionSaveError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidMagic => formatter.write_str("invalid expedition session save magic"),
            Self::UnexpectedEnd => formatter.write_str("truncated expedition session save"),
            Self::InvalidUtf8 { field } => {
                write!(formatter, "invalid UTF-8 in expedition session save {field}")
            }
            Self::MetadataTooLong { field, length } => write!(
                formatter,
                "expedition session save {field} length {length} exceeds the v1 bound"
            ),
            Self::StringTooLong { field, length } => write!(
                formatter,
                "expedition session save {field} length {length} exceeds the v1 string bound"
            ),
            Self::FutureVersion { found } => write!(
                formatter,
                "expedition session save format {found} is newer than this reader"
            ),
            Self::TrailingBytes => formatter.write_str("expedition session save has trailing bytes"),
            Self::InvalidPhase(value) => write!(
                formatter,
                "expedition session save has invalid phase {value}"
            ),
            Self::InvalidFacing(value) => write!(
                formatter,
                "expedition session save has invalid facing {value}"
            ),
            Self::InvalidHealth => {
                formatter.write_str("expedition session save has invalid health state")
            }
            Self::WorldIdentityMismatch => formatter.write_str(
                "expedition session save world identity does not match the supplied world",
            ),
            Self::MissingFloorOnePopulation => formatter.write_str(
                "expedition session save needs a Floor 1 population but the supplied world has none",
            ),
            Self::ActorPlacementNotFound(index) => write!(
                formatter,
                "expedition session save references missing placement index {index}"
            ),
            Self::ActorIdZero => {
                formatter.write_str("expedition session save actor identifier cannot be zero")
            }
            Self::DuplicateActorId(id) => {
                write!(formatter, "expedition session save repeats actor identifier {id}")
            }
            Self::DuplicateActorPlacement(index) => write!(
                formatter,
                "expedition session save repeats actor placement index {index}"
            ),
            Self::InvalidActorCount(count) => write!(
                formatter,
                "expedition session save actor count {count} exceeds the v1 bound"
            ),
            Self::InvalidState(reason) => {
                write!(formatter, "expedition session save has invalid state: {reason}")
            }
            Self::ExpeditionSession(error) => write!(formatter, "expedition session error: {error}"),
            Self::SaveManifest(error) => write!(formatter, "save manifest error: {error}"),
            Self::SaveStorage(error) => write!(formatter, "save storage error: {error}"),
            Self::NoSave => formatter.write_str("no expedition session save exists in the repository"),
            Self::MissingSaveChunk => formatter.write_str(
                "save manifest does not contain an expedition-session-v2 or v1 chunk",
            ),
            Self::GameBuildMismatch { expected, found } => write!(
                formatter,
                "save game build {found:?} does not match the expected build {expected:?}"
            ),
            Self::Generation(error) => write!(formatter, "world regeneration error: {error}"),
        }
    }
}

impl std::error::Error for ExpeditionSessionSaveError {}

impl From<SaveStorageError> for ExpeditionSessionSaveError {
    fn from(error: SaveStorageError) -> Self {
        Self::SaveStorage(error.to_string())
    }
}

impl From<ExpeditionSessionError> for ExpeditionSessionSaveError {
    fn from(error: ExpeditionSessionError) -> Self {
        Self::ExpeditionSession(error)
    }
}

impl From<SaveManifestError> for ExpeditionSessionSaveError {
    fn from(error: SaveManifestError) -> Self {
        Self::SaveManifest(error)
    }
}

/// Saved identity and state for one Floor 1 actor.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ActorSaveState {
    pub id: u32,
    pub placement_index: u16,
    pub tile: TileCoord,
    pub health_current: u8,
    pub health_maximum: u8,
    pub health_invulnerability: u16,
    pub ai_tick: u64,
    pub last_movement_tick: u64,
    pub stun_ticks_remaining: u32,
    pub attack_telegraph_ticks: u32,
    pub facing: Facing,
}

/// Versioned, canonical DTO for a generated expedition session.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ExpeditionSessionSave {
    format_version: u16,
    master_seed: MasterSeed,
    region_slot: u8,
    visual_requirement_id: String,
    lineage: ExpeditionGenerationLineage,
    phase: ExpeditionSessionPhase,
    tick: u64,
    player_position: WorldPos,
    player_facing: Facing,
    player_health_current: u8,
    player_health_maximum: u8,
    player_health_invulnerability: u16,
    player_attack_cooldown: u8,
    player_attack_flash: u8,
    player_attack_combo_count: u8,
    player_attack_combo_window: u8,
    last_stand_attacker_id: u32,
    last_stand_ticks_remaining: u16,
    last_stand_slowmo_counter: u8,
    inventory_item_definition_id: Option<String>,
    inventory_category: Option<String>,
    inventory_rarity_ref: Option<String>,
    floor_one_actors: Vec<ActorSaveState>,
}

impl ExpeditionSessionSave {
    /// Constructs the DTO from its constituent parts. Used by
    /// `GeneratedExpeditionSession::to_save_dto`.
    #[must_use]
    pub fn new(
        master_seed: MasterSeed,
        region_slot: u8,
        visual_requirement_id: String,
        lineage: ExpeditionGenerationLineage,
        phase: ExpeditionSessionPhase,
        tick: u64,
        player_position: WorldPos,
        player_facing: Facing,
        player_health_current: u8,
        player_health_maximum: u8,
        player_health_invulnerability: u16,
        player_attack_cooldown: u8,
        player_attack_flash: u8,
        player_attack_combo_count: u8,
        player_attack_combo_window: u8,
        last_stand_attacker_id: u32,
        last_stand_ticks_remaining: u16,
        last_stand_slowmo_counter: u8,
        inventory_item_definition_id: Option<String>,
        inventory_category: Option<String>,
        inventory_rarity_ref: Option<String>,
        floor_one_actors: Vec<ActorSaveState>,
    ) -> Self {
        Self {
            format_version: EXPEDITION_SESSION_SAVE_V2,
            master_seed,
            region_slot,
            visual_requirement_id,
            lineage,
            phase,
            tick,
            player_position,
            player_facing,
            player_health_current,
            player_health_maximum,
            player_health_invulnerability,
            player_attack_cooldown,
            player_attack_flash,
            player_attack_combo_count,
            player_attack_combo_window,
            last_stand_attacker_id,
            last_stand_ticks_remaining,
            last_stand_slowmo_counter,
            inventory_item_definition_id,
            inventory_category,
            inventory_rarity_ref,
            floor_one_actors,
        }
    }

    /// Builds the DTO from the current transient session.
    #[must_use]
    pub fn from_session(session: &GeneratedExpeditionSession) -> Self {
        session.to_save_dto()
    }

    /// Reconstitutes a session using the supplied generated world. The world's
    /// identity must match the saved identity exactly.
    pub fn to_session(
        self,
        world: GeneratedExpeditionWorld,
    ) -> Result<GeneratedExpeditionSession, ExpeditionSessionSaveError> {
        self.validate_basic_state()?;
        if self.master_seed != world.master_seed()
            || self.region_slot != world.region_slot()
            || self.visual_requirement_id != world.visual_requirement_id()
            || &self.lineage != world.lineage()
        {
            return Err(ExpeditionSessionSaveError::WorldIdentityMismatch);
        }

        let inventory = ExpeditionInventory::from_parts(
            self.inventory_item_definition_id.clone(),
            self.inventory_category.clone(),
            self.inventory_rarity_ref.clone(),
        )
        .ok_or(ExpeditionSessionSaveError::InvalidState(
            "inventory fields are incomplete",
        ))?;

        let player_tile = PlayerState::collision_anchor_tile_at(self.player_position).ok_or(
            ExpeditionSessionSaveError::InvalidState(
                "player position is outside coordinate bounds",
            ),
        )?;
        if world
            .area(self.phase.active_area())
            .tiles()
            .tile_kind(player_tile)
            != Some(TileKind::Floor)
        {
            return Err(ExpeditionSessionSaveError::InvalidState(
                "player position is not on a floor tile",
            ));
        }

        let player = PlayerState::from_parts(self.player_position, self.player_facing);
        let player_health = Health::from_parts(
            self.player_health_current,
            self.player_health_maximum,
            self.player_health_invulnerability,
        )
        .ok_or(ExpeditionSessionSaveError::InvalidHealth)?;
        let player_attack = MeleeAttackState::from_parts(
            self.player_attack_cooldown,
            self.player_attack_flash,
            self.player_attack_combo_count,
            self.player_attack_combo_window,
        );
        let last_stand_attacker = if self.last_stand_attacker_id == 0 {
            None
        } else {
            LocalEntityId::from_raw(self.last_stand_attacker_id)
        };

        let mut active_actors = Vec::new();
        if !self.floor_one_actors.is_empty() {
            let Some(population) = world.floor_one_population() else {
                return Err(ExpeditionSessionSaveError::MissingFloorOnePopulation);
            };

            let mut placement_by_index: std::collections::BTreeMap<u16, _> =
                std::collections::BTreeMap::new();
            for placement in population.placements() {
                placement_by_index.insert(placement.placement_index(), placement);
            }

            for actor in self.floor_one_actors {
                let Some(placement) = placement_by_index.get(&actor.placement_index) else {
                    return Err(ExpeditionSessionSaveError::ActorPlacementNotFound(
                        actor.placement_index,
                    ));
                };
                if world
                    .area(ExpeditionArea::DungeonFloorOne)
                    .tiles()
                    .tile_kind(actor.tile)
                    != Some(TileKind::Floor)
                {
                    return Err(ExpeditionSessionSaveError::InvalidState(
                        "actor position is not on a floor tile",
                    ));
                }
                let health = Health::from_parts(
                    actor.health_current,
                    actor.health_maximum,
                    actor.health_invulnerability,
                )
                .ok_or(ExpeditionSessionSaveError::InvalidHealth)?;
                let entity_id = LocalEntityId::from_raw(actor.id)
                    .ok_or(ExpeditionSessionSaveError::ActorIdZero)?;
                let payload = GeneratedExpeditionActorState::from_parts(
                    actor.placement_index,
                    actor.tile,
                    health,
                    placement.enemy_family_ref().to_owned(),
                    placement.enemy_archetype_id().to_owned(),
                    placement.role().to_owned(),
                    placement.behavior_refs().to_vec(),
                    placement.presentation_requirement_ids().to_vec(),
                    actor.ai_tick,
                    actor.last_movement_tick,
                    actor.stun_ticks_remaining,
                    actor.attack_telegraph_ticks,
                    actor.facing,
                );
                active_actors.push(LocalEntity::new(entity_id, payload));
            }
        }

        let floor_one_actors = LocalEntityRoster::reconstruct(active_actors);

        Ok(GeneratedExpeditionSession::from_parts(
            self.tick,
            self.phase,
            player,
            player_health,
            player_attack,
            world,
            floor_one_actors,
            last_stand_attacker,
            self.last_stand_ticks_remaining,
            self.last_stand_slowmo_counter,
            inventory,
        ))
    }

    fn validate_basic_state(&self) -> Result<(), ExpeditionSessionSaveError> {
        if self.region_slot == 0 || self.region_slot > 25 {
            return Err(ExpeditionSessionSaveError::InvalidState(
                "region slot is outside 1..=25",
            ));
        }
        if Health::from_parts(
            self.player_health_current,
            self.player_health_maximum,
            self.player_health_invulnerability,
        )
        .is_none()
        {
            return Err(ExpeditionSessionSaveError::InvalidHealth);
        }
        if self.player_attack_combo_count > 1
            || self.player_attack_cooldown > 12
            || self.player_attack_flash > 4
            || self.player_attack_combo_window > 18
        {
            return Err(ExpeditionSessionSaveError::InvalidState(
                "player attack state exceeds its runtime bounds",
            ));
        }
        match self.phase {
            ExpeditionSessionPhase::PlayerDefeated if self.player_health_current != 0 => {
                return Err(ExpeditionSessionSaveError::InvalidState(
                    "defeated phase requires zero player health",
                ));
            }
            phase
                if phase != ExpeditionSessionPhase::PlayerDefeated
                    && self.player_health_current == 0 =>
            {
                return Err(ExpeditionSessionSaveError::InvalidState(
                    "active phase requires living player health",
                ));
            }
            _ => {}
        }
        if self.phase == ExpeditionSessionPhase::LastStand {
            if self.last_stand_attacker_id == 0 || self.last_stand_ticks_remaining == 0 {
                return Err(ExpeditionSessionSaveError::InvalidState(
                    "last-stand phase requires an attacker and remaining time",
                ));
            }
        } else if self.last_stand_attacker_id != 0
            || self.last_stand_ticks_remaining != 0
            || self.last_stand_slowmo_counter != 0
        {
            return Err(ExpeditionSessionSaveError::InvalidState(
                "last-stand fields are only valid during last stand",
            ));
        }
        let actor_count = u32::try_from(self.floor_one_actors.len()).unwrap_or(u32::MAX);
        if actor_count > MAX_SAVED_ACTORS {
            return Err(ExpeditionSessionSaveError::InvalidActorCount(actor_count));
        }
        let mut ids = BTreeSet::new();
        let mut placements = BTreeSet::new();
        for actor in &self.floor_one_actors {
            if actor.id == 0 {
                return Err(ExpeditionSessionSaveError::ActorIdZero);
            }
            if !ids.insert(actor.id) {
                return Err(ExpeditionSessionSaveError::DuplicateActorId(actor.id));
            }
            if !placements.insert(actor.placement_index) {
                return Err(ExpeditionSessionSaveError::DuplicateActorPlacement(
                    actor.placement_index,
                ));
            }
            if Health::from_parts(
                actor.health_current,
                actor.health_maximum,
                actor.health_invulnerability,
            )
            .is_none()
            {
                return Err(ExpeditionSessionSaveError::InvalidHealth);
            }
            if actor.ai_tick > self.tick || actor.last_movement_tick > self.tick {
                return Err(ExpeditionSessionSaveError::InvalidState(
                    "actor timing is ahead of the session tick",
                ));
            }
        }
        if self.last_stand_attacker_id != 0 && !ids.contains(&self.last_stand_attacker_id) {
            return Err(ExpeditionSessionSaveError::InvalidState(
                "last-stand attacker is not an active actor",
            ));
        }
        let inventory_fields = [
            self.inventory_item_definition_id.is_some(),
            self.inventory_category.is_some(),
            self.inventory_rarity_ref.is_some(),
        ];
        if inventory_fields.iter().any(|present| *present)
            && !inventory_fields.iter().all(|present| *present)
        {
            return Err(ExpeditionSessionSaveError::InvalidState(
                "inventory fields are incomplete",
            ));
        }
        Ok(())
    }

    /// Encodes the DTO as a canonical v2 byte payload suitable for a save chunk.
    pub fn encode(&self) -> Result<Vec<u8>, ExpeditionSessionSaveError> {
        self.validate_basic_state()?;
        let mut bytes = Vec::new();
        bytes.extend_from_slice(MAGIC);
        bytes.extend_from_slice(&self.format_version.to_le_bytes());
        bytes.extend_from_slice(self.master_seed.as_bytes());
        bytes.push(self.region_slot);
        write_string(&mut bytes, &self.visual_requirement_id)?;

        write_string(&mut bytes, self.lineage.content_version())?;
        write_string(&mut bytes, self.lineage.world_slice_generator_version())?;
        write_string(
            &mut bytes,
            self.lineage.expedition_preview_generator_version(),
        )?;
        write_string(&mut bytes, self.lineage.dungeon_preview_generator_version())?;

        bytes.push(phase_to_u8(self.phase));
        bytes.extend_from_slice(&self.tick.to_le_bytes());
        bytes.extend_from_slice(&self.player_position.x_units().to_le_bytes());
        bytes.extend_from_slice(&self.player_position.y_units().to_le_bytes());
        bytes.push(facing_to_u8(self.player_facing));
        bytes.push(self.player_health_current);
        bytes.push(self.player_health_maximum);
        bytes.extend_from_slice(&self.player_health_invulnerability.to_le_bytes());
        bytes.push(self.player_attack_cooldown);
        bytes.push(self.player_attack_flash);
        bytes.push(self.player_attack_combo_count);
        bytes.push(self.player_attack_combo_window);
        bytes.extend_from_slice(&(self.last_stand_attacker_id).to_le_bytes());
        bytes.extend_from_slice(&self.last_stand_ticks_remaining.to_le_bytes());
        bytes.push(self.last_stand_slowmo_counter);
        write_optional_string(&mut bytes, self.inventory_item_definition_id.as_deref())?;
        write_optional_string(&mut bytes, self.inventory_category.as_deref())?;
        write_optional_string(&mut bytes, self.inventory_rarity_ref.as_deref())?;

        bytes.extend_from_slice(&(self.floor_one_actors.len() as u32).to_le_bytes());
        for actor in &self.floor_one_actors {
            if actor.id == 0 {
                return Err(ExpeditionSessionSaveError::ActorIdZero);
            }
            bytes.extend_from_slice(&actor.id.to_le_bytes());
            bytes.extend_from_slice(&actor.placement_index.to_le_bytes());
            bytes.extend_from_slice(&actor.tile.x().to_le_bytes());
            bytes.extend_from_slice(&actor.tile.y().to_le_bytes());
            bytes.push(actor.health_current);
            bytes.push(actor.health_maximum);
            bytes.extend_from_slice(&actor.health_invulnerability.to_le_bytes());
            bytes.extend_from_slice(&actor.ai_tick.to_le_bytes());
            bytes.extend_from_slice(&actor.last_movement_tick.to_le_bytes());
            bytes.extend_from_slice(&actor.stun_ticks_remaining.to_le_bytes());
            bytes.extend_from_slice(&actor.attack_telegraph_ticks.to_le_bytes());
            bytes.push(facing_to_u8(actor.facing));
        }

        Ok(bytes)
    }

    /// Decodes and validates a canonical v1 or v2 byte payload.
    pub fn decode(bytes: &[u8]) -> Result<Self, ExpeditionSessionSaveError> {
        if bytes.len() < MAGIC.len() + FORMAT_VERSION_SIZE + MASTER_SEED_BYTES + 1 {
            return Err(ExpeditionSessionSaveError::UnexpectedEnd);
        }

        let mut reader = Reader::new(bytes);
        if reader.read_exact(MAGIC.len())? != MAGIC {
            return Err(ExpeditionSessionSaveError::InvalidMagic);
        }

        let format_version = reader.read_u16()?;
        if !matches!(
            format_version,
            EXPEDITION_SESSION_SAVE_V1 | EXPEDITION_SESSION_SAVE_V2
        ) {
            return Err(ExpeditionSessionSaveError::FutureVersion {
                found: format_version,
            });
        }

        let master_seed = MasterSeed::from_bytes(reader.read_array()?);
        let region_slot = reader.read_u8()?;
        let visual_requirement_id = reader.read_string("visual_requirement_id")?;

        let lineage = ExpeditionGenerationLineage::new(
            reader.read_string("content_version")?,
            reader.read_string("world_slice_generator_version")?,
            reader.read_string("expedition_preview_generator_version")?,
            reader.read_string("dungeon_preview_generator_version")?,
        );

        let phase = phase_from_u8(reader.read_u8()?)?;
        let tick = reader.read_u64()?;
        let player_x = reader.read_i64()?;
        let player_y = reader.read_i64()?;
        let player_facing = facing_from_u8(reader.read_u8()?)?;
        let player_health_current = reader.read_u8()?;
        let player_health_maximum = reader.read_u8()?;
        let player_health_invulnerability = reader.read_u16()?;
        let player_attack_cooldown = reader.read_u8()?;
        let player_attack_flash = reader.read_u8()?;
        let player_attack_combo_count = reader.read_u8()?;
        let player_attack_combo_window = reader.read_u8()?;
        let last_stand_attacker_id = reader.read_u32()?;
        let last_stand_ticks_remaining = reader.read_u16()?;
        let last_stand_slowmo_counter = reader.read_u8()?;
        let (inventory_item_definition_id, inventory_category, inventory_rarity_ref) =
            if format_version >= EXPEDITION_SESSION_SAVE_V2 {
                (
                    reader.read_optional_string("inventory_item_definition_id")?,
                    reader.read_optional_string("inventory_category")?,
                    reader.read_optional_string("inventory_rarity_ref")?,
                )
            } else {
                (None, None, None)
            };

        let actor_count = reader.read_u32()?;
        if actor_count > MAX_SAVED_ACTORS {
            return Err(ExpeditionSessionSaveError::InvalidActorCount(actor_count));
        }
        if actor_count as usize > reader.remaining() / ACTOR_ENCODED_BYTES {
            return Err(ExpeditionSessionSaveError::UnexpectedEnd);
        }
        let mut floor_one_actors = Vec::with_capacity(actor_count as usize);
        for _ in 0..actor_count {
            let id = reader.read_u32()?;
            let placement_index = reader.read_u16()?;
            let tile_x = reader.read_i32()?;
            let tile_y = reader.read_i32()?;
            let health_current = reader.read_u8()?;
            let health_maximum = reader.read_u8()?;
            let health_invulnerability = reader.read_u16()?;
            let ai_tick = reader.read_u64()?;
            let last_movement_tick = reader.read_u64()?;
            let stun_ticks_remaining = reader.read_u32()?;
            let attack_telegraph_ticks = reader.read_u32()?;
            let facing = facing_from_u8(reader.read_u8()?)?;
            floor_one_actors.push(ActorSaveState {
                id,
                placement_index,
                tile: TileCoord::new(tile_x, tile_y),
                health_current,
                health_maximum,
                health_invulnerability,
                ai_tick,
                last_movement_tick,
                stun_ticks_remaining,
                attack_telegraph_ticks,
                facing,
            });
        }

        if !reader.is_finished() {
            return Err(ExpeditionSessionSaveError::TrailingBytes);
        }

        let save = Self {
            format_version,
            master_seed,
            region_slot,
            visual_requirement_id,
            lineage,
            phase,
            tick,
            player_position: WorldPos::from_units(player_x, player_y),
            player_facing,
            player_health_current,
            player_health_maximum,
            player_health_invulnerability,
            player_attack_cooldown,
            player_attack_flash,
            player_attack_combo_count,
            player_attack_combo_window,
            last_stand_attacker_id,
            last_stand_ticks_remaining,
            last_stand_slowmo_counter,
            inventory_item_definition_id,
            inventory_category,
            inventory_rarity_ref,
            floor_one_actors,
        };
        save.validate_basic_state()?;
        Ok(save)
    }

    /// Wraps the encoded DTO as a save chunk with the current v2 chunk ID.
    pub fn to_save_chunk(&self) -> Result<SaveChunk, ExpeditionSessionSaveError> {
        Ok(SaveChunk::new("expedition-session-v2", self.encode()?)?)
    }

    /// Writes this DTO as a v2 save document to the supplied repository.
    pub fn save_to_repository(
        &self,
        repository: &SaveRepository,
        game_build: impl Into<String>,
    ) -> Result<CommitReceipt, ExpeditionSessionSaveError> {
        let chunk = self.to_save_chunk()?;
        let manifest = SaveManifest::new(
            game_build,
            self.master_seed,
            SaveVersionSet::current_v2(),
            vec![chunk],
        )?;
        repository.commit(&manifest).map_err(Into::into)
    }
}

/// Loads the canonical expedition-session chunk from the repository, regenerates
/// the generated world from the saved identity using the supplied content
/// catalogs, and reconstitutes the session.
pub fn load_from_repository(
    repository: &SaveRepository,
    game_build: impl AsRef<str>,
    content_catalog: &ValdothPass08Catalog,
    encounter_catalog: &ValdothEncounterCatalog,
) -> Result<(GeneratedExpeditionWorld, GeneratedExpeditionSession), ExpeditionSessionSaveError> {
    let manifest = match repository.recover()? {
        RecoveryOutcome::NoSave => return Err(ExpeditionSessionSaveError::NoSave),
        RecoveryOutcome::PrimaryIntact(m)
        | RecoveryOutcome::CandidatePromoted(m)
        | RecoveryOutcome::BackupRestored(m) => m,
    };

    let expected = game_build.as_ref();
    if manifest.game_build() != expected {
        return Err(ExpeditionSessionSaveError::GameBuildMismatch {
            expected: expected.to_owned(),
            found: manifest.game_build().to_owned(),
        });
    }

    let chunk = manifest
        .chunks()
        .iter()
        .find(|c| c.id() == "expedition-session-v2")
        .or_else(|| {
            manifest
                .chunks()
                .iter()
                .find(|c| c.id() == "expedition-session-v1")
        })
        .ok_or(ExpeditionSessionSaveError::MissingSaveChunk)?;

    let dto = ExpeditionSessionSave::decode(chunk.bytes())?;
    let world = regenerate_world(&dto, content_catalog, encounter_catalog)?;
    let session = dto.to_session(world.clone())?;
    Ok((world, session))
}

/// Regenerates the full immutable world from the save identity. This includes
/// the preview, encounter plan, floor population, Floor 1 combat intent, and
/// deterministic second-floor geometry so loaded sessions reconstruct the same
/// authored combat logic and navigation state.
fn regenerate_world(
    dto: &ExpeditionSessionSave,
    content_catalog: &ValdothPass08Catalog,
    encounter_catalog: &ValdothEncounterCatalog,
) -> Result<GeneratedExpeditionWorld, ExpeditionSessionSaveError> {
    let master_seed = dto.master_seed;
    let region_slot = dto.region_slot;

    let preview = ValdothExpeditionPreviewGenerator
        .generate(content_catalog, master_seed, region_slot)
        .map_err(|error| generation_error(&error))?;

    let encounter = ValdothDungeonEncounterPlanGenerator
        .generate(
            encounter_catalog,
            master_seed,
            region_slot,
            preview.dungeon().floor_number(),
        )
        .map_err(|error| generation_error(&error))?;

    let population = ValdothFloorPopulationGenerator
        .generate(
            master_seed,
            preview.dungeon().tiles(),
            preview.dungeon().entrance(),
            preview.dungeon().descent(),
            &encounter,
        )
        .map_err(|error| generation_error(&error))?;

    let combat_intent = ValdothDungeonCombatIntentGenerator
        .generate(encounter_catalog, master_seed, &encounter)
        .map_err(|error| generation_error(&error))?;

    let world = preview
        .into_runtime_world_with_floor_one_encounter(encounter)
        .map_err(|error| generation_error(&error))?
        .with_floor_one_population(population)
        .map_err(|error| generation_error(&error))?
        .with_floor_one_combat_intent(combat_intent)
        .map_err(|error| generation_error(&error))?;

    Ok(world)
}

fn generation_error<E: std::fmt::Display>(error: E) -> ExpeditionSessionSaveError {
    ExpeditionSessionSaveError::Generation(error.to_string())
}

fn phase_to_u8(phase: ExpeditionSessionPhase) -> u8 {
    match phase {
        ExpeditionSessionPhase::ExploringOverworld => 0,
        ExpeditionSessionPhase::ExploringDungeonFloorOne => 1,
        ExpeditionSessionPhase::FloorOneComplete => 2,
        ExpeditionSessionPhase::PlayerDefeated => 3,
        ExpeditionSessionPhase::LastStand => 4,
        ExpeditionSessionPhase::ExploringDungeonFloorTwo => 5,
        ExpeditionSessionPhase::FloorTwoComplete => 6,
    }
}

fn phase_from_u8(value: u8) -> Result<ExpeditionSessionPhase, ExpeditionSessionSaveError> {
    match value {
        0 => Ok(ExpeditionSessionPhase::ExploringOverworld),
        1 => Ok(ExpeditionSessionPhase::ExploringDungeonFloorOne),
        2 => Ok(ExpeditionSessionPhase::FloorOneComplete),
        3 => Ok(ExpeditionSessionPhase::PlayerDefeated),
        4 => Ok(ExpeditionSessionPhase::LastStand),
        5 => Ok(ExpeditionSessionPhase::ExploringDungeonFloorTwo),
        6 => Ok(ExpeditionSessionPhase::FloorTwoComplete),
        _ => Err(ExpeditionSessionSaveError::InvalidPhase(value)),
    }
}

fn facing_to_u8(facing: Facing) -> u8 {
    match facing {
        Facing::Up => 0,
        Facing::Down => 1,
        Facing::Left => 2,
        Facing::Right => 3,
    }
}

fn facing_from_u8(value: u8) -> Result<Facing, ExpeditionSessionSaveError> {
    match value {
        0 => Ok(Facing::Up),
        1 => Ok(Facing::Down),
        2 => Ok(Facing::Left),
        3 => Ok(Facing::Right),
        _ => Err(ExpeditionSessionSaveError::InvalidFacing(value)),
    }
}

fn write_string(bytes: &mut Vec<u8>, value: &str) -> Result<(), ExpeditionSessionSaveError> {
    let length = value.len();
    if length > STRING_LENGTH_MAX {
        return Err(ExpeditionSessionSaveError::StringTooLong {
            field: "string",
            length,
        });
    }
    if length > crate::save::manifest::MAX_METADATA_BYTES {
        return Err(ExpeditionSessionSaveError::MetadataTooLong {
            field: "metadata",
            length,
        });
    }
    bytes.extend_from_slice(&(length as u32).to_le_bytes());
    bytes.extend_from_slice(value.as_bytes());
    Ok(())
}

fn write_optional_string(
    bytes: &mut Vec<u8>,
    value: Option<&str>,
) -> Result<(), ExpeditionSessionSaveError> {
    match value {
        Some(value) => {
            bytes.push(1);
            write_string(bytes, value)
        }
        None => {
            bytes.push(0);
            Ok(())
        }
    }
}

struct Reader<'a> {
    bytes: &'a [u8],
    position: usize,
}

impl<'a> Reader<'a> {
    const fn new(bytes: &'a [u8]) -> Self {
        Self { bytes, position: 0 }
    }

    fn read_exact(&mut self, length: usize) -> Result<&'a [u8], ExpeditionSessionSaveError> {
        let end = self
            .position
            .checked_add(length)
            .ok_or(ExpeditionSessionSaveError::UnexpectedEnd)?;
        let value = self
            .bytes
            .get(self.position..end)
            .ok_or(ExpeditionSessionSaveError::UnexpectedEnd)?;
        self.position = end;
        Ok(value)
    }

    fn read_array<const N: usize>(&mut self) -> Result<[u8; N], ExpeditionSessionSaveError> {
        self.read_exact(N)?
            .try_into()
            .map_err(|_| ExpeditionSessionSaveError::UnexpectedEnd)
    }

    fn read_u8(&mut self) -> Result<u8, ExpeditionSessionSaveError> {
        Ok(u8::from_le_bytes(self.read_array()?))
    }

    fn read_u16(&mut self) -> Result<u16, ExpeditionSessionSaveError> {
        Ok(u16::from_le_bytes(self.read_array()?))
    }

    fn read_u32(&mut self) -> Result<u32, ExpeditionSessionSaveError> {
        Ok(u32::from_le_bytes(self.read_array()?))
    }

    fn read_u64(&mut self) -> Result<u64, ExpeditionSessionSaveError> {
        Ok(u64::from_le_bytes(self.read_array()?))
    }

    fn read_i64(&mut self) -> Result<i64, ExpeditionSessionSaveError> {
        Ok(i64::from_le_bytes(self.read_array()?))
    }

    fn read_i32(&mut self) -> Result<i32, ExpeditionSessionSaveError> {
        Ok(i32::from_le_bytes(self.read_array()?))
    }

    fn read_string(&mut self, field: &'static str) -> Result<String, ExpeditionSessionSaveError> {
        let length = usize::try_from(self.read_u32()?).expect("u32 fits usize");
        if length > crate::save::manifest::MAX_METADATA_BYTES {
            return Err(ExpeditionSessionSaveError::MetadataTooLong { field, length });
        }
        let bytes = self.read_exact(length)?;
        let value = core::str::from_utf8(bytes)
            .map_err(|_| ExpeditionSessionSaveError::InvalidUtf8 { field })?
            .to_owned();
        Ok(value)
    }

    fn read_optional_string(
        &mut self,
        field: &'static str,
    ) -> Result<Option<String>, ExpeditionSessionSaveError> {
        match self.read_u8()? {
            0 => Ok(None),
            1 => self.read_string(field).map(Some),
            _ => Err(ExpeditionSessionSaveError::InvalidState(
                "optional save field has an invalid presence marker",
            )),
        }
    }

    const fn is_finished(&self) -> bool {
        self.position == self.bytes.len()
    }

    const fn remaining(&self) -> usize {
        self.bytes.len().saturating_sub(self.position)
    }
}

#[cfg(test)]
mod tests {
    use super::{ActorSaveState, EXPEDITION_SESSION_SAVE_V1, ExpeditionSessionSave};
    use crate::{
        game::{
            expedition_session::{GeneratedExpeditionSession, boxed_floor_grid},
            player::movement::Facing,
        },
        generation::master_seed::MasterSeed,
        input::{ActionState, SemanticAction},
        world::{
            coordinates::TileCoord,
            tiles::TileKind,
            world_state::{ExpeditionGenerationLineage, GeneratedExpeditionWorld},
        },
    };

    fn no_actor_world() -> GeneratedExpeditionWorld {
        let overworld = boxed_floor_grid();
        let mut dungeon = boxed_floor_grid();
        // Make the descent distinct from the entrance so the layout is valid.
        assert!(dungeon.set_tile_kind(TileCoord::new(5, 5), TileKind::Floor));
        GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x28; 32]),
            1,
            "visual-v1".to_owned(),
            ExpeditionGenerationLineage::new(
                "content-v1".to_owned(),
                "slice-v1".to_owned(),
                "expedition-v1".to_owned(),
                "dungeon-v1".to_owned(),
            ),
            overworld,
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
            dungeon,
            TileCoord::new(2, 3),
            TileCoord::new(5, 5),
        )
        .expect("valid no-actor test world")
    }

    #[test]
    fn session_roundtrips_through_canonical_bytes() {
        let world = no_actor_world();
        let mut session = GeneratedExpeditionSession::new(world.clone()).expect("session starts");
        for _ in 0..8 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("tick advances");
        }

        let save = ExpeditionSessionSave::from_session(&session);
        let encoded = save.encode().expect("encode succeeds");
        let decoded = ExpeditionSessionSave::decode(&encoded).expect("decode succeeds");
        let loaded = decoded.to_session(world).expect("session reconstitutes");

        assert_eq!(loaded, session);
    }

    #[test]
    fn reconstitution_rejects_mismatched_world_identity() {
        let world = no_actor_world();
        let session = GeneratedExpeditionSession::new(world.clone()).expect("session starts");
        let save = ExpeditionSessionSave::from_session(&session);

        let different_world = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x29; 32]),
            1,
            "visual-v1".to_owned(),
            ExpeditionGenerationLineage::new(
                "content-v1".to_owned(),
                "slice-v1".to_owned(),
                "expedition-v1".to_owned(),
                "dungeon-v1".to_owned(),
            ),
            boxed_floor_grid(),
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
            boxed_floor_grid(),
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
        )
        .expect("different but valid world");

        assert!(matches!(
            save.to_session(different_world),
            Err(super::ExpeditionSessionSaveError::WorldIdentityMismatch)
        ));
    }

    #[test]
    fn decoder_rejects_invalid_magic() {
        let mut encoded = no_actor_session_bytes();
        encoded[0] = b'X';
        assert!(matches!(
            ExpeditionSessionSave::decode(&encoded),
            Err(super::ExpeditionSessionSaveError::InvalidMagic)
        ));
    }

    #[test]
    fn decoder_rejects_future_format_version() {
        let mut encoded = no_actor_session_bytes();
        // Magic is 8 bytes; format version starts at offset 8.
        encoded[8] = 0xff;
        encoded[9] = 0xff;
        assert!(matches!(
            ExpeditionSessionSave::decode(&encoded),
            Err(super::ExpeditionSessionSaveError::FutureVersion { found: 0xffff })
        ));
    }

    #[test]
    fn decoder_rejects_trailing_bytes() {
        let mut encoded = no_actor_session_bytes();
        encoded.push(0x00);
        assert!(matches!(
            ExpeditionSessionSave::decode(&encoded),
            Err(super::ExpeditionSessionSaveError::TrailingBytes)
        ));
    }

    #[test]
    fn save_rejects_actor_timing_ahead_of_session_tick() {
        let world = no_actor_world();
        let session = GeneratedExpeditionSession::new(world.clone()).expect("session starts");
        let mut save = ExpeditionSessionSave::from_session(&session);
        save.floor_one_actors.push(ActorSaveState {
            id: 1,
            placement_index: 1,
            tile: TileCoord::new(3, 3),
            health_current: 1,
            health_maximum: 1,
            health_invulnerability: 0,
            ai_tick: 0,
            last_movement_tick: 1,
            stun_ticks_remaining: 0,
            attack_telegraph_ticks: 0,
            facing: Facing::Down,
        });

        assert!(matches!(
            save.to_session(world),
            Err(super::ExpeditionSessionSaveError::InvalidState(
                "actor timing is ahead of the session tick"
            ))
        ));
    }

    #[test]
    fn save_rejects_duplicate_actor_identity() {
        let world = no_actor_world();
        let session = GeneratedExpeditionSession::new(world).expect("session starts");
        let mut save = ExpeditionSessionSave::from_session(&session);
        let actor = ActorSaveState {
            id: 1,
            placement_index: 1,
            tile: TileCoord::new(3, 3),
            health_current: 1,
            health_maximum: 1,
            health_invulnerability: 0,
            ai_tick: 0,
            last_movement_tick: 0,
            stun_ticks_remaining: 0,
            attack_telegraph_ticks: 0,
            facing: Facing::Down,
        };
        save.floor_one_actors = vec![actor.clone(), actor];

        assert!(matches!(
            save.encode(),
            Err(super::ExpeditionSessionSaveError::DuplicateActorId(1))
        ));
    }

    #[test]
    fn v2_save_roundtrips_carried_reward_inventory() {
        let world = no_actor_world();
        let session = GeneratedExpeditionSession::new(world.clone()).expect("session starts");
        let mut save = ExpeditionSessionSave::from_session(&session);
        save.inventory_item_definition_id = Some("item.test.reward".to_owned());
        save.inventory_category = Some("weapon".to_owned());
        save.inventory_rarity_ref = Some("rarity.rare".to_owned());

        let decoded = ExpeditionSessionSave::decode(&save.encode().expect("encode succeeds"))
            .expect("v2 decode succeeds");
        let loaded = decoded.to_session(world).expect("session reconstitutes");
        let inventory = loaded.snapshot().inventory();
        assert_eq!(inventory.item_definition_id(), Some("item.test.reward"));
        assert_eq!(inventory.category(), Some("weapon"));
        assert_eq!(inventory.rarity_ref(), Some("rarity.rare"));
    }

    #[test]
    fn v1_save_payload_still_decodes_with_empty_inventory() {
        let world = no_actor_world();
        let session = GeneratedExpeditionSession::new(world).expect("session starts");
        let v2 = ExpeditionSessionSave::from_session(&session)
            .encode()
            .expect("v2 encode succeeds");
        let actor_count_offset = v2.len() - 4;
        let mut v1 = v2;
        v1.drain(actor_count_offset - 3..actor_count_offset);
        v1[8..10].copy_from_slice(&EXPEDITION_SESSION_SAVE_V1.to_le_bytes());

        let decoded = ExpeditionSessionSave::decode(&v1).expect("v1 decode succeeds");
        let loaded = decoded.to_session(no_actor_world()).expect("session loads");
        assert!(loaded.snapshot().inventory().is_empty());
    }

    fn no_actor_session_bytes() -> Vec<u8> {
        let world = no_actor_world();
        let session = GeneratedExpeditionSession::new(world).expect("no-actor session starts");
        ExpeditionSessionSave::from_session(&session)
            .encode()
            .expect("encode for test fixture")
    }
}
