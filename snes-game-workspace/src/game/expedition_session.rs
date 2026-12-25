//! Deterministic, playable session over one generated expedition world.
//!
//! This is the first narrow bridge from generated semantic geometry to player
//! movement. It owns transient player position, bounded player health, area
//! transition, and the Floor 1 completion condition. Generation, rendering,
//! SDL/input devices, AI, loot, saves, and final progression remain outside it.

use std::fmt;

use crate::{
    game::{
        collision::{
            hurtboxes::Hurtbox, narrowphase::AxisAlignedBox, tile_grid::collides_with_solid_tiles,
        },
        entities::{core::LocalEntityId, lifecycle::LocalEntityRoster},
        player::{
            abilities::{MELEE_DAMAGE, MeleeAttackState, MeleeStrike},
            health::{Health, HealthSnapshot},
            movement::{PlayerSnapshot, PlayerState, movement_intent},
        },
    },
    input::ActionState,
    world::{
        coordinates::{TileCoord, WORLD_UNITS_PER_LOGICAL_PIXEL, WorldDelta, WorldPos},
        tiles::TileGrid,
        world_state::{ExpeditionArea, ExpeditionAreaLayout, GeneratedExpeditionWorld},
    },
};

const PLAYER_SPAWN_OFFSET_X_PIXELS: i64 = 2;
const PLAYER_SPAWN_OFFSET_Y_PIXELS: i64 = -2;
const GENERATED_ACTOR_BODY_OFFSET_PIXELS: i64 = 4;
const GENERATED_ACTOR_BODY_SIZE_PIXELS: i64 = 8;
const GENERATED_ACTOR_CONTACT_PADDING_PIXELS: i64 = 2;
const GENERATED_PLAYER_MAXIMUM_HEALTH: u8 = 4;
const GENERATED_ACTOR_BASE_HEALTH: u8 = 1;
const GENERATED_ACTOR_MAXIMUM_HEALTH_CAP: u8 = 3;
const GENERATED_ACTOR_HEALTH_COST_MICROS_PER_POINT: u64 = 750_000;
const GENERATED_PLAYER_CONTACT_DAMAGE: u8 = 1;
const GENERATED_PLAYER_CONTACT_IMMUNITY_TICKS: u16 = 30;

/// The explicit lifecycle of the bounded first generated expedition.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ExpeditionSessionPhase {
    ExploringOverworld,
    ExploringDungeonFloorOne,
    FloorOneComplete,
    PlayerDefeated,
}

impl ExpeditionSessionPhase {
    #[must_use]
    pub const fn active_area(self) -> ExpeditionArea {
        match self {
            Self::ExploringOverworld => ExpeditionArea::OverworldRoute,
            Self::ExploringDungeonFloorOne | Self::FloorOneComplete | Self::PlayerDefeated => {
                ExpeditionArea::DungeonFloorOne
            }
        }
    }
}

/// The observable outcome of exactly one authoritative session tick.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct ExpeditionAdvance {
    transitioned_to_dungeon: bool,
    reached_floor_one_descent: bool,
    player_defeated: bool,
}

impl ExpeditionAdvance {
    #[must_use]
    pub const fn transitioned_to_dungeon(self) -> bool {
        self.transitioned_to_dungeon
    }

    #[must_use]
    pub const fn reached_floor_one_descent(self) -> bool {
        self.reached_floor_one_descent
    }

    #[must_use]
    pub const fn player_defeated(self) -> bool {
        self.player_defeated
    }
}

/// Failure in transient generated-expedition session movement.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ExpeditionSessionError {
    TickOverflow,
    CoordinateOverflow,
    ActorIdExhausted,
}

impl fmt::Display for ExpeditionSessionError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::TickOverflow => write!(formatter, "generated expedition tick counter overflowed"),
            Self::CoordinateOverflow => {
                write!(
                    formatter,
                    "generated expedition coordinate calculation overflowed"
                )
            }
            Self::ActorIdExhausted => {
                write!(
                    formatter,
                    "generated expedition actor identity range exhausted"
                )
            }
        }
    }
}

impl std::error::Error for ExpeditionSessionError {}

/// One immutable authored placement materialized into transient session actor
/// state. It has runtime identity, bounded health, and a deterministic solid
/// body, but it still has no AI, movement, authored attack, loot, persistence,
/// replay hash, or save identity.
#[derive(Clone, Debug, Eq, PartialEq)]
struct GeneratedExpeditionActorState {
    placement_index: u16,
    tile: TileCoord,
    health: Health,
    enemy_family_ref: String,
    enemy_archetype_id: String,
    role: String,
    behavior_refs: Vec<String>,
    presentation_requirement_ids: Vec<String>,
}

impl GeneratedExpeditionActorState {
    fn from_placement(
        placement: &crate::generation::dungeons::encounter_population::GeneratedEncounterPlacement,
        maximum_health: u8,
    ) -> Self {
        Self {
            placement_index: placement.placement_index(),
            tile: placement.tile(),
            health: Health::new(maximum_health)
                .expect("generated actor maximum health is non-zero"),
            enemy_family_ref: placement.enemy_family_ref().to_owned(),
            enemy_archetype_id: placement.enemy_archetype_id().to_owned(),
            role: placement.role().to_owned(),
            behavior_refs: placement.behavior_refs().to_vec(),
            presentation_requirement_ids: placement.presentation_requirement_ids().to_vec(),
        }
    }
}

/// Read-only projection of one generated expedition actor.
///
/// The `id` is a deterministic session-local runtime identity. It is not an
/// authored content ID and not a persistent save ID.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct GeneratedExpeditionActorSnapshot<'a> {
    id: LocalEntityId,
    placement_index: u16,
    tile: TileCoord,
    health: HealthSnapshot,
    enemy_family_ref: &'a str,
    enemy_archetype_id: &'a str,
    role: &'a str,
    behavior_refs: &'a [String],
    presentation_requirement_ids: &'a [String],
}

impl<'a> GeneratedExpeditionActorSnapshot<'a> {
    #[must_use]
    pub const fn id(self) -> LocalEntityId {
        self.id
    }

    #[must_use]
    pub const fn placement_index(self) -> u16 {
        self.placement_index
    }

    #[must_use]
    pub const fn tile(self) -> TileCoord {
        self.tile
    }

    #[must_use]
    pub const fn health(self) -> HealthSnapshot {
        self.health
    }

    #[must_use]
    pub const fn enemy_family_ref(self) -> &'a str {
        self.enemy_family_ref
    }

    #[must_use]
    pub const fn enemy_archetype_id(self) -> &'a str {
        self.enemy_archetype_id
    }

    #[must_use]
    pub const fn role(self) -> &'a str {
        self.role
    }

    #[must_use]
    pub const fn behavior_refs(self) -> &'a [String] {
        self.behavior_refs
    }

    #[must_use]
    pub const fn presentation_requirement_ids(self) -> &'a [String] {
        self.presentation_requirement_ids
    }
}

/// Borrowed, read-only projection for application presentation and tests.
/// It cannot mutate the world/session and contains no renderer, device, or save
/// implementation type.
#[derive(Clone, Copy, Debug)]
pub struct GeneratedExpeditionSessionSnapshot<'a> {
    tick: u64,
    phase: ExpeditionSessionPhase,
    player: PlayerSnapshot,
    player_health: HealthSnapshot,
    player_is_attacking: bool,
    world: &'a GeneratedExpeditionWorld,
    floor_one_actors: &'a LocalEntityRoster<GeneratedExpeditionActorState>,
}

impl<'a> GeneratedExpeditionSessionSnapshot<'a> {
    #[must_use]
    pub const fn tick(self) -> u64 {
        self.tick
    }

    #[must_use]
    pub const fn phase(self) -> ExpeditionSessionPhase {
        self.phase
    }

    #[must_use]
    pub const fn player(self) -> PlayerSnapshot {
        self.player
    }

    #[must_use]
    pub const fn player_health(self) -> HealthSnapshot {
        self.player_health
    }

    #[must_use]
    pub const fn player_is_attacking(self) -> bool {
        self.player_is_attacking
    }

    /// Tile containing the center of the player's collision footprint. This
    /// is the session's interaction/navigation position, not the sprite's
    /// top-left visual tile.
    #[must_use]
    pub fn player_tile(self) -> Option<TileCoord> {
        PlayerState::collision_anchor_tile_at(self.player.position())
    }

    #[must_use]
    pub const fn area(self) -> ExpeditionArea {
        self.phase.active_area()
    }

    #[must_use]
    pub const fn layout(self) -> &'a ExpeditionAreaLayout {
        self.world.area(self.area())
    }

    #[must_use]
    pub const fn tiles(self) -> &'a TileGrid {
        self.layout().tiles()
    }

    #[must_use]
    pub const fn objective(self) -> TileCoord {
        self.layout().objective()
    }

    #[must_use]
    pub const fn region_slot(self) -> u8 {
        self.world.region_slot()
    }

    #[must_use]
    pub const fn master_seed(self) -> crate::generation::master_seed::MasterSeed {
        self.world.master_seed()
    }

    #[must_use]
    pub fn visual_requirement_id(self) -> &'a str {
        self.world.visual_requirement_id()
    }

    #[must_use]
    pub const fn lineage(self) -> &'a crate::world::world_state::ExpeditionGenerationLineage {
        self.world.lineage()
    }

    /// Read-only authored encounter plan attached to this world's Floor 1.
    /// It remains absent for legacy/generated worlds that predate the pass.
    #[must_use]
    pub const fn floor_one_encounter(
        self,
    ) -> Option<&'a crate::generation::dungeons::encounters::GeneratedDungeonEncounterPlan> {
        self.world.floor_one_encounter()
    }

    /// Read-only authored behavior/difficulty intent attached to Floor 1.
    /// It is not an actor roster or a combat simulation.
    #[must_use]
    pub const fn floor_one_combat_intent(
        self,
    ) -> Option<
        &'a crate::generation::dungeons::encounters::combat_intent::GeneratedDungeonCombatIntent,
    > {
        self.world.floor_one_combat_intent()
    }

    /// Read-only immutable source population for the active Floor 1 area. These
    /// remain the generated input descriptors; session actor snapshots below
    /// are the transient runtime materialization.
    #[must_use]
    pub const fn active_floor_population(
        self,
    ) -> Option<&'a crate::generation::dungeons::encounter_population::GeneratedFloorPopulation>
    {
        match self.phase.active_area() {
            ExpeditionArea::OverworldRoute => None,
            ExpeditionArea::DungeonFloorOne => self.world.floor_one_population(),
        }
    }

    /// Session-owned actors currently active in the generated expedition view.
    ///
    /// The returned values are read-only snapshots over transient session state.
    /// Floor 1 actors are hidden while the player is still on the overworld
    /// route; they remain observable after Floor 1 completion so diagnostics can
    /// prove the session froze movement without discarding actor state.
    #[must_use]
    pub fn active_floor_actors(self) -> Vec<GeneratedExpeditionActorSnapshot<'a>> {
        match self.phase.active_area() {
            ExpeditionArea::OverworldRoute => Vec::new(),
            ExpeditionArea::DungeonFloorOne => self.floor_one_actor_snapshots(),
        }
    }

    /// All transient Floor 1 actors materialized for this session, regardless
    /// of the active area. Tests use this to prove construction happened at the
    /// gameplay-session boundary without reading mutable actor state.
    #[must_use]
    pub fn floor_one_actor_snapshots(self) -> Vec<GeneratedExpeditionActorSnapshot<'a>> {
        self.floor_one_actors
            .iter()
            .map(|actor| {
                let payload = actor.payload();
                GeneratedExpeditionActorSnapshot {
                    id: actor.id(),
                    placement_index: payload.placement_index,
                    tile: payload.tile,
                    health: payload.health.snapshot(),
                    enemy_family_ref: &payload.enemy_family_ref,
                    enemy_archetype_id: &payload.enemy_archetype_id,
                    role: &payload.role,
                    behavior_refs: &payload.behavior_refs,
                    presentation_requirement_ids: &payload.presentation_requirement_ids,
                }
            })
            .collect()
    }
}

/// Single-writer transient gameplay state for one generated town-to-dungeon
/// expedition. Its immutable world input contains exact content/generator
/// lineage but this type has no persistence contract yet.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedExpeditionSession {
    tick: u64,
    phase: ExpeditionSessionPhase,
    player: PlayerState,
    player_health: Health,
    player_attack: MeleeAttackState,
    world: GeneratedExpeditionWorld,
    floor_one_actors: LocalEntityRoster<GeneratedExpeditionActorState>,
}

impl GeneratedExpeditionSession {
    pub fn new(world: GeneratedExpeditionWorld) -> Result<Self, ExpeditionSessionError> {
        let player = PlayerState::new(player_position_for_tile(
            world.area(ExpeditionArea::OverworldRoute).arrival(),
        )?);
        let mut floor_one_actors = LocalEntityRoster::new();
        if let Some(population) = world.floor_one_population() {
            for placement in population.placements() {
                let maximum_health =
                    generated_actor_maximum_health(placement, world.floor_one_combat_intent());
                floor_one_actors
                    .spawn(GeneratedExpeditionActorState::from_placement(
                        placement,
                        maximum_health,
                    ))
                    .map_err(|_| ExpeditionSessionError::ActorIdExhausted)?;
            }
        }
        Ok(Self {
            tick: 0,
            phase: ExpeditionSessionPhase::ExploringOverworld,
            player,
            player_health: Health::new(GENERATED_PLAYER_MAXIMUM_HEALTH)
                .expect("generated player maximum health is non-zero"),
            player_attack: MeleeAttackState::default(),
            world,
            floor_one_actors,
        })
    }

    #[must_use]
    pub const fn tick(&self) -> u64 {
        self.tick
    }

    /// Consumes one device-free action snapshot, resolves X-then-Y semantic
    /// tile collision, and crosses to Floor 1 when the town route objective is
    /// reached. Reaching Floor 1's descent freezes movement because subsequent
    /// floor generation is intentionally not part of this pass.
    pub fn advance(
        &mut self,
        actions: ActionState,
    ) -> Result<ExpeditionAdvance, ExpeditionSessionError> {
        let mut outcome = ExpeditionAdvance::default();
        if self.phase == ExpeditionSessionPhase::PlayerDefeated || !self.player_health.is_alive() {
            self.phase = ExpeditionSessionPhase::PlayerDefeated;
            self.player_attack = MeleeAttackState::default();
        } else if self.phase != ExpeditionSessionPhase::FloorOneComplete {
            self.player_health.advance_tick();
            self.player_attack.advance_tick();
            let intent = movement_intent(actions);
            if let Some(facing) = intent.facing() {
                self.player.set_facing(facing);
            }
            self.resolve_axis(intent.delta().x_units(), 0)?;
            self.resolve_axis(0, intent.delta().y_units())?;
            if let Some(strike) = self.player_attack.try_start(
                actions,
                self.player.position(),
                self.player.snapshot().facing(),
            ) {
                self.resolve_melee_strike(strike)?;
            }
            self.resolve_actor_contact()?;
            if !self.player_health.is_alive() {
                self.phase = ExpeditionSessionPhase::PlayerDefeated;
                self.player_attack = MeleeAttackState::default();
                outcome.player_defeated = true;
            }
            self.resolve_area_objective(&mut outcome)?;
        }
        self.tick = self
            .tick
            .checked_add(1)
            .ok_or(ExpeditionSessionError::TickOverflow)?;
        Ok(outcome)
    }

    #[must_use]
    pub fn snapshot(&self) -> GeneratedExpeditionSessionSnapshot<'_> {
        GeneratedExpeditionSessionSnapshot {
            tick: self.tick,
            phase: self.phase,
            player: self.player.snapshot(),
            player_health: self.player_health.snapshot(),
            player_is_attacking: self.player_attack.is_visually_active(),
            world: &self.world,
            floor_one_actors: &self.floor_one_actors,
        }
    }

    fn resolve_axis(&mut self, x_units: i64, y_units: i64) -> Result<(), ExpeditionSessionError> {
        if x_units == 0 && y_units == 0 {
            return Ok(());
        }
        let candidate = self
            .player
            .position()
            .checked_offset(WorldDelta::from_units(x_units, y_units))
            .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
        let bounds = PlayerState::collision_box_at(candidate)
            .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
        if !collides_with_solid_tiles(self.current_layout().tiles(), bounds)
            && !self.collides_with_active_actor(bounds)?
        {
            self.player.set_position(candidate);
        }
        Ok(())
    }

    fn collides_with_active_actor(
        &self,
        bounds: AxisAlignedBox,
    ) -> Result<bool, ExpeditionSessionError> {
        if self.phase != ExpeditionSessionPhase::ExploringDungeonFloorOne {
            return Ok(false);
        }
        for actor in self.floor_one_actors.iter() {
            let actor_bounds = actor_body_for_tile(actor.payload().tile)?;
            if actor_bounds.overlaps(bounds) {
                return Ok(true);
            }
        }
        Ok(false)
    }

    fn resolve_area_objective(
        &mut self,
        outcome: &mut ExpeditionAdvance,
    ) -> Result<(), ExpeditionSessionError> {
        let at_objective = PlayerState::collision_anchor_tile_at(self.player.position())
            == Some(self.current_layout().objective());
        if !at_objective {
            return Ok(());
        }
        match self.phase {
            ExpeditionSessionPhase::ExploringOverworld => {
                self.phase = ExpeditionSessionPhase::ExploringDungeonFloorOne;
                self.player
                    .set_position(player_position_for_tile(self.current_layout().arrival())?);
                outcome.transitioned_to_dungeon = true;
            }
            ExpeditionSessionPhase::ExploringDungeonFloorOne => {
                self.phase = ExpeditionSessionPhase::FloorOneComplete;
                self.player_attack = MeleeAttackState::default();
                outcome.reached_floor_one_descent = true;
            }
            ExpeditionSessionPhase::FloorOneComplete | ExpeditionSessionPhase::PlayerDefeated => {}
        }
        Ok(())
    }

    fn resolve_melee_strike(&mut self, strike: MeleeStrike) -> Result<(), ExpeditionSessionError> {
        if self.phase != ExpeditionSessionPhase::ExploringDungeonFloorOne {
            return Ok(());
        }
        let mut hit_actor_id = None;
        for actor in self.floor_one_actors.iter() {
            let hurtbox = Hurtbox::new(actor_body_for_tile(actor.payload().tile)?);
            if hurtbox.is_hit_by(strike.hitbox()) {
                hit_actor_id = Some(actor.id());
                break;
            }
        }
        let Some(hit_actor_id) = hit_actor_id else {
            return Ok(());
        };
        let actor = self
            .floor_one_actors
            .get_mut(hit_actor_id)
            .expect("active generated actor remained present during one deterministic tick");
        actor.health.receive_damage(MELEE_DAMAGE, 0);
        if !actor.health.is_alive() {
            self.floor_one_actors.despawn(hit_actor_id);
        }
        Ok(())
    }

    fn resolve_actor_contact(&mut self) -> Result<(), ExpeditionSessionError> {
        if self.phase != ExpeditionSessionPhase::ExploringDungeonFloorOne {
            return Ok(());
        }
        let player_bounds = PlayerState::collision_box_at(self.player.position())
            .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
        for actor in self.floor_one_actors.iter() {
            let contact_box = actor_contact_box_for_tile(actor.payload().tile)?;
            if player_bounds.overlaps(contact_box) {
                self.player_health.receive_damage(
                    GENERATED_PLAYER_CONTACT_DAMAGE,
                    GENERATED_PLAYER_CONTACT_IMMUNITY_TICKS,
                );
                break;
            }
        }
        Ok(())
    }

    fn current_layout(&self) -> &ExpeditionAreaLayout {
        self.world.area(self.phase.active_area())
    }
}

fn player_position_for_tile(tile: TileCoord) -> Result<WorldPos, ExpeditionSessionError> {
    WorldPos::from_tile(tile)
        .and_then(|origin| {
            origin.checked_offset(WorldDelta::from_units(
                PLAYER_SPAWN_OFFSET_X_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
                PLAYER_SPAWN_OFFSET_Y_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
            ))
        })
        .ok_or(ExpeditionSessionError::CoordinateOverflow)
}

fn actor_body_for_tile(tile: TileCoord) -> Result<AxisAlignedBox, ExpeditionSessionError> {
    let origin = WorldPos::from_tile(tile)
        .and_then(|tile_origin| {
            let offset_units =
                GENERATED_ACTOR_BODY_OFFSET_PIXELS.checked_mul(WORLD_UNITS_PER_LOGICAL_PIXEL)?;
            tile_origin.checked_offset(WorldDelta::from_units(offset_units, offset_units))
        })
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    let size_units = GENERATED_ACTOR_BODY_SIZE_PIXELS
        .checked_mul(WORLD_UNITS_PER_LOGICAL_PIXEL)
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    AxisAlignedBox::new(origin, size_units, size_units)
        .ok_or(ExpeditionSessionError::CoordinateOverflow)
}

fn actor_contact_box_for_tile(tile: TileCoord) -> Result<AxisAlignedBox, ExpeditionSessionError> {
    let padding_units = GENERATED_ACTOR_CONTACT_PADDING_PIXELS
        .checked_mul(WORLD_UNITS_PER_LOGICAL_PIXEL)
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    let body = actor_body_for_tile(tile)?;
    let origin = body
        .origin()
        .checked_offset(WorldDelta::from_units(-padding_units, -padding_units))
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    AxisAlignedBox::new(
        origin,
        body.width_units()
            .checked_add(
                padding_units
                    .checked_mul(2)
                    .ok_or(ExpeditionSessionError::CoordinateOverflow)?,
            )
            .ok_or(ExpeditionSessionError::CoordinateOverflow)?,
        body.height_units()
            .checked_add(
                padding_units
                    .checked_mul(2)
                    .ok_or(ExpeditionSessionError::CoordinateOverflow)?,
            )
            .ok_or(ExpeditionSessionError::CoordinateOverflow)?,
    )
    .ok_or(ExpeditionSessionError::CoordinateOverflow)
}

fn generated_actor_maximum_health(
    placement: &crate::generation::dungeons::encounter_population::GeneratedEncounterPlacement,
    combat_intent: Option<
        &crate::generation::dungeons::encounters::combat_intent::GeneratedDungeonCombatIntent,
    >,
) -> u8 {
    let Some(combat_intent) = combat_intent else {
        return GENERATED_ACTOR_BASE_HEALTH;
    };
    let Some(enemy_intent) = combat_intent.enemies().iter().find(|enemy| {
        enemy.enemy_archetype_id() == placement.enemy_archetype_id()
            && enemy.role() == placement.role()
    }) else {
        return GENERATED_ACTOR_BASE_HEALTH;
    };
    let total_cost_micros = enemy_intent
        .behaviors()
        .iter()
        .map(|behavior| behavior.difficulty_cost_micros())
        .sum::<u64>();
    let additional_health = (total_cost_micros / GENERATED_ACTOR_HEALTH_COST_MICROS_PER_POINT).min(
        u64::from(GENERATED_ACTOR_MAXIMUM_HEALTH_CAP - GENERATED_ACTOR_BASE_HEALTH),
    ) as u8;
    GENERATED_ACTOR_BASE_HEALTH + additional_health
}

#[cfg(test)]
mod tests {
    use super::{
        ExpeditionSessionPhase, GeneratedExpeditionActorState, GeneratedExpeditionSession,
    };
    use crate::{
        game::player::health::Health,
        generation::master_seed::MasterSeed,
        input::{ActionState, SemanticAction},
        world::{
            coordinates::TileCoord,
            tiles::{TileGrid, TileKind},
            world_state::{ExpeditionGenerationLineage, GeneratedExpeditionWorld},
        },
    };

    #[test]
    fn generated_session_stops_at_semantic_walls_without_changing_area() {
        let grid = boxed_floor_grid();
        let world = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x20; 32]),
            1,
            "visual-v1".to_owned(),
            ExpeditionGenerationLineage::new(
                "content-v1".to_owned(),
                "slice-v1".to_owned(),
                "expedition-v1".to_owned(),
                "dungeon-v1".to_owned(),
            ),
            grid.clone(),
            TileCoord::new(3, 3),
            TileCoord::new(5, 3),
            grid,
            TileCoord::new(3, 3),
            TileCoord::new(5, 3),
        )
        .expect("valid bounded world");
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");

        for _ in 0..32 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveUp]))
                .expect("wall movement tick succeeds");
        }
        let at_wall = session.snapshot();
        assert_eq!(at_wall.phase(), ExpeditionSessionPhase::ExploringOverworld);
        assert_eq!(at_wall.player_tile(), Some(TileCoord::new(3, 1)));
        let player = at_wall.player();

        session
            .advance(ActionState::from_held([SemanticAction::MoveUp]))
            .expect("blocked wall movement tick succeeds");
        assert_eq!(session.snapshot().player(), player);
    }

    #[test]
    fn generated_floor_one_actor_body_blocks_direct_player_movement() {
        let grid = boxed_floor_grid();
        let world = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x21; 32]),
            1,
            "visual-v1".to_owned(),
            ExpeditionGenerationLineage::new(
                "content-v1".to_owned(),
                "slice-v1".to_owned(),
                "expedition-v1".to_owned(),
                "dungeon-v1".to_owned(),
            ),
            grid.clone(),
            TileCoord::new(3, 3),
            TileCoord::new(5, 3),
            grid,
            TileCoord::new(3, 3),
            TileCoord::new(5, 3),
        )
        .expect("valid bounded world");
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");
        session.phase = ExpeditionSessionPhase::ExploringDungeonFloorOne;
        session
            .floor_one_actors
            .spawn(GeneratedExpeditionActorState {
                placement_index: 1,
                tile: TileCoord::new(4, 3),
                health: Health::new(1).expect("test actor health is non-zero"),
                enemy_family_ref: "family.test".to_owned(),
                enemy_archetype_id: "enemy.test".to_owned(),
                role: "frontline".to_owned(),
                behavior_refs: vec!["behavior.test".to_owned()],
                presentation_requirement_ids: vec!["presentation.test".to_owned()],
            })
            .expect("test actor id allocates");
        for _ in 0..16 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("actor collision movement tick succeeds");
        }
        let blocked = session.snapshot().player();
        for _ in 0..16 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("actor collision movement tick succeeds");
        }

        assert_eq!(session.snapshot().player(), blocked);
        assert_ne!(session.snapshot().player_tile(), Some(TileCoord::new(5, 3)));
    }

    #[test]
    fn generated_floor_one_actor_can_be_defeated_by_player_melee() {
        let mut session = floor_one_session_with_actor(1);
        for _ in 0..16 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("approach tick succeeds");
        }

        assert_eq!(session.snapshot().active_floor_actors().len(), 1);
        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("attack tick succeeds");

        assert!(session.snapshot().active_floor_actors().is_empty());
        for _ in 0..24 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("movement through defeated actor succeeds");
        }
        assert_eq!(session.snapshot().player_tile(), Some(TileCoord::new(5, 3)));
    }

    #[test]
    fn generated_floor_one_actor_contact_can_defeat_and_freeze_the_player() {
        let mut session = floor_one_session_with_actor(3);
        let mut defeated = false;
        for _ in 0..160 {
            let outcome = session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("contact tick succeeds");
            defeated |= outcome.player_defeated();
            if session.snapshot().phase() == ExpeditionSessionPhase::PlayerDefeated {
                break;
            }
        }

        let defeated_snapshot = session.snapshot();
        assert!(defeated);
        assert_eq!(
            defeated_snapshot.phase(),
            ExpeditionSessionPhase::PlayerDefeated
        );
        assert!(!defeated_snapshot.player_health().is_alive());
        let frozen_player = defeated_snapshot.player();

        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("defeated freeze tick succeeds");
        assert_eq!(session.snapshot().player(), frozen_player);
        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::PlayerDefeated
        );
    }

    fn floor_one_session_with_actor(actor_health: u8) -> GeneratedExpeditionSession {
        let grid = boxed_floor_grid();
        let world = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x28; 32]),
            1,
            "visual-v1".to_owned(),
            ExpeditionGenerationLineage::new(
                "content-v1".to_owned(),
                "slice-v1".to_owned(),
                "expedition-v1".to_owned(),
                "dungeon-v1".to_owned(),
            ),
            grid.clone(),
            TileCoord::new(3, 3),
            TileCoord::new(5, 3),
            grid,
            TileCoord::new(3, 3),
            TileCoord::new(5, 3),
        )
        .expect("valid bounded world");
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");
        session.phase = ExpeditionSessionPhase::ExploringDungeonFloorOne;
        session
            .floor_one_actors
            .spawn(GeneratedExpeditionActorState {
                placement_index: 1,
                tile: TileCoord::new(4, 3),
                health: Health::new(actor_health).expect("test actor health is non-zero"),
                enemy_family_ref: "family.test".to_owned(),
                enemy_archetype_id: "enemy.test".to_owned(),
                role: "frontline".to_owned(),
                behavior_refs: vec!["behavior.test".to_owned()],
                presentation_requirement_ids: vec!["presentation.test".to_owned()],
            })
            .expect("test actor id allocates");
        session
    }

    fn boxed_floor_grid() -> TileGrid {
        let mut grid = TileGrid::filled(7, 7, TileKind::Floor).expect("small valid grid");
        for coordinate in 0..7 {
            assert!(grid.set_tile_kind(TileCoord::new(coordinate, 0), TileKind::Wall));
            assert!(grid.set_tile_kind(TileCoord::new(coordinate, 6), TileKind::Wall));
            assert!(grid.set_tile_kind(TileCoord::new(0, coordinate), TileKind::Wall));
            assert!(grid.set_tile_kind(TileCoord::new(6, coordinate), TileKind::Wall));
        }
        grid
    }
}
