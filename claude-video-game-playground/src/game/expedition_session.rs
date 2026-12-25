//! Deterministic, playable session over one generated expedition world.
//!
//! This is the first narrow bridge from generated semantic geometry to player
//! movement. It owns transient player position, bounded player health, area
//! transition, Floor 1 actor AI, melee combat, the last-stand window, and the
//! Floor 1 completion condition. Generation, rendering, SDL/input devices,
//! loot, and final progression remain outside it.

use std::{collections::BTreeSet, fmt};

use crate::{
    game::{
        collision::{
            hurtboxes::Hurtbox, narrowphase::AxisAlignedBox, tile_grid::collides_with_solid_tiles,
        },
        entities::{core::LocalEntityId, lifecycle::LocalEntityRoster},
        expedition_session_save::{ActorSaveState, ExpeditionSessionSave},
        inventory::{ExpeditionInventory, ExpeditionInventorySnapshot},
        player::{
            abilities::{MELEE_DAMAGE, MeleeAttackState, MeleeStrike},
            health::{Health, HealthSnapshot},
            movement::{Facing, PlayerSnapshot, PlayerState, movement_intent},
        },
    },
    generation::dungeons::encounters::combat_intent::GeneratedDungeonCombatIntent,
    input::ActionState,
    world::{
        coordinates::{TileCoord, WORLD_UNITS_PER_LOGICAL_PIXEL, WorldDelta, WorldPos},
        tiles::{TileGrid, TileKind},
        world_state::{ExpeditionArea, ExpeditionAreaLayout, GeneratedExpeditionWorld},
    },
};

const GENERATED_ACTOR_BODY_OFFSET_PIXELS: i64 = 4;
const GENERATED_ACTOR_BODY_SIZE_PIXELS: i64 = 8;
const GENERATED_ACTOR_CONTACT_PADDING_PIXELS: i64 = 2;
const GENERATED_PLAYER_MAXIMUM_HEALTH: u8 = 4;
const GENERATED_ACTOR_BASE_HEALTH: u8 = 3;
const GENERATED_PLAYER_CONTACT_IMMUNITY_TICKS: u16 = 30;
const GENERATED_ACTOR_AI_UPDATE_INTERVAL_TICKS: u64 = 20;
const GENERATED_ACTOR_CHASE_RANGE_TILES: i32 = 8;
const GENERATED_ACTOR_FLEE_HEALTH_THRESHOLD: u8 = 1;
const GENERATED_ACTOR_MELEE_STUN_TICKS: u32 = 40;
const GENERATED_ACTOR_MELEE_RANGE_TILES: i32 = 2;
const GENERATED_ACTOR_MELEE_COOLDOWN_TICKS: u32 = 20;
const GENERATED_ACTOR_MELEE_TELEGRAPH_TICKS: u32 = 10;
const GENERATED_ACTOR_MELEE_DAMAGE: u8 = 1;
const GENERATED_PLAYER_MELEE_KNOCKBACK_TILES: i32 = 1;
const MELEE_COMBO_BONUS_DAMAGE: u8 = 1;
const MELEE_COMBO_KNOCKBACK_TILES: i32 = 2;
/// Total duration of the last-stand revenge window in game ticks (~1.5s at
/// 60fps). Long enough to react and swing once at close range.
const LAST_STAND_WINDOW_TICKS: u16 = 90;
/// One out of every `LAST_STAND_SLOWMO_DIVISOR` ticks advances enemy AI while
/// the player is in the last-stand window. The player's own state advances
/// every tick, giving the perceived slow-motion advantage.
const LAST_STAND_SLOWMO_DIVISOR: u8 = 4;
/// Health value the player is held at during a last-stand window and after a
/// successful revenge kill. Chosen so a single follow-up hit still kills the
/// player, keeping the mechanic a comeback rather than a heal.
const LAST_STAND_SURVIVAL_HEALTH: u8 = 1;

/// Bounded set of authored role pressures parsed from an actor's first
/// `behavior_ref`. Each maps to a small deterministic AI variation. Unknown or
/// empty behavior refs fall back to the default chase/attack pattern.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum ActorBehaviorRole {
    Chase,
    TelegraphThenCommit,
    RetreatAndReset,
    RouteDenial,
    BaitAndCounter,
    ForcedReposition,
}

impl ActorBehaviorRole {
    /// Parses the authored role pressure from a real Valdoth behavior ref id.
    /// The ids end with a known `mechanic_<role_pressure>` or `<role_pressure>`
    /// token; the role pressure is one of the Pass 06 authored values.
    #[must_use]
    fn from_behavior_ref(behavior_ref: &str) -> Self {
        const ROLE_PRESSURES: &[(&str, ActorBehaviorRole)] = &[
            (
                "telegraph_then_commit",
                ActorBehaviorRole::TelegraphThenCommit,
            ),
            ("route_denial", ActorBehaviorRole::RouteDenial),
            ("forced_reposition", ActorBehaviorRole::ForcedReposition),
            ("retreat_and_reset", ActorBehaviorRole::RetreatAndReset),
            ("bait_and_counter", ActorBehaviorRole::BaitAndCounter),
            ("resource_contest", ActorBehaviorRole::Chase),
            ("ally_dependency", ActorBehaviorRole::Chase),
            ("terrain_dependency", ActorBehaviorRole::RouteDenial),
            ("cadence_break", ActorBehaviorRole::BaitAndCounter),
            ("line_control", ActorBehaviorRole::RouteDenial),
            ("corpse_interaction", ActorBehaviorRole::BaitAndCounter),
            ("signal_chain", ActorBehaviorRole::Chase),
        ];
        for (suffix, role) in ROLE_PRESSURES {
            if behavior_ref.ends_with(suffix) {
                return *role;
            }
        }
        Self::Chase
    }

    #[must_use]
    fn flee_health_threshold(self) -> u8 {
        match self {
            Self::RetreatAndReset => 2,
            _ => GENERATED_ACTOR_FLEE_HEALTH_THRESHOLD,
        }
    }

    #[must_use]
    fn chase_range_tiles(self) -> i32 {
        match self {
            Self::BaitAndCounter => GENERATED_ACTOR_CHASE_RANGE_TILES / 2,
            _ => GENERATED_ACTOR_CHASE_RANGE_TILES,
        }
    }

    #[must_use]
    fn patrol_when_player_in_chase_range(self) -> bool {
        matches!(self, Self::BaitAndCounter)
    }

    #[must_use]
    fn target_is_objective(self) -> bool {
        matches!(self, Self::RouteDenial)
    }

    #[must_use]
    fn prefers_flank(self) -> bool {
        matches!(self, Self::ForcedReposition)
    }

    /// How many ticks an actor of this behavior role spends winding up before
    /// its melee attack lands. Distinct roles give the player different readable
    /// windows. Chase is the authored default; TelegraphThenCommit is slow and
    /// deliberate; BaitAndCounter is fast; RouteDenial is a medium area denial.
    #[must_use]
    fn melee_telegraph_ticks(self) -> u32 {
        match self {
            Self::TelegraphThenCommit => 20,
            Self::BaitAndCounter => 5,
            Self::RouteDenial => 15,
            Self::ForcedReposition => 10,
            Self::RetreatAndReset => 8,
            Self::Chase => GENERATED_ACTOR_MELEE_TELEGRAPH_TICKS,
        }
    }

    /// Melee damage dealt when this behavior role's attack resolves. Roles with
    /// a heavy committed strike (TelegraphThenCommit) hit harder; roles that
    /// rely on speed or repositioning hit for the base value.
    #[must_use]
    fn melee_damage(self) -> u8 {
        match self {
            Self::TelegraphThenCommit => 2,
            _ => GENERATED_ACTOR_MELEE_DAMAGE,
        }
    }

    /// How many tiles away the actor can telegraph and resolve a melee attack.
    /// Roles that rely on closing or holding position use the default two-tile
    /// reach; fast skirmishers have a shorter reach.
    #[must_use]
    fn melee_reach_tiles(self) -> i32 {
        match self {
            Self::BaitAndCounter | Self::RetreatAndReset => 1,
            _ => GENERATED_ACTOR_MELEE_RANGE_TILES,
        }
    }
}

/// The explicit lifecycle of the bounded first generated expedition.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ExpeditionSessionPhase {
    ExploringOverworld,
    ExploringDungeonFloorOne,
    FloorOneComplete,
    ExploringDungeonFloorTwo,
    FloorTwoComplete,
    /// Deterministic slow-motion revenge window after fatal damage. The player
    /// keeps full control for a short window and can survive by killing the
    /// specific enemy that dealt the fatal blow. Enemy AI advances at a
    /// reduced cadence during this window.
    LastStand,
    PlayerDefeated,
}

impl ExpeditionSessionPhase {
    #[must_use]
    pub const fn active_area(self) -> ExpeditionArea {
        match self {
            Self::ExploringOverworld => ExpeditionArea::OverworldRoute,
            Self::ExploringDungeonFloorOne
            | Self::FloorOneComplete
            | Self::LastStand
            | Self::PlayerDefeated => ExpeditionArea::DungeonFloorOne,
            Self::ExploringDungeonFloorTwo | Self::FloorTwoComplete => {
                ExpeditionArea::DungeonFloorTwo
            }
        }
    }

    /// Whether the player-driven combat gameplay (movement, attacks, actor
    /// AI) is currently active. Floor 1 combat runs during both normal
    /// exploration and the last-stand slow-mo window.
    #[must_use]
    pub const fn is_floor_one_combat_active(self) -> bool {
        matches!(self, Self::ExploringDungeonFloorOne | Self::LastStand)
    }

    #[must_use]
    pub const fn is_exploration_active(self) -> bool {
        matches!(
            self,
            Self::ExploringDungeonFloorOne | Self::ExploringDungeonFloorTwo | Self::LastStand
        )
    }
}

/// The observable outcome of exactly one authoritative session tick.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct ExpeditionAdvance {
    transitioned_to_dungeon: bool,
    reached_floor_one_descent: bool,
    transitioned_to_floor_two: bool,
    used_inventory_item: bool,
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
    pub const fn transitioned_to_floor_two(self) -> bool {
        self.transitioned_to_floor_two
    }

    #[must_use]
    pub const fn used_inventory_item(self) -> bool {
        self.used_inventory_item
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

impl From<crate::game::entities::lifecycle::LocalEntityLifecycleError> for ExpeditionSessionError {
    fn from(err: crate::game::entities::lifecycle::LocalEntityLifecycleError) -> Self {
        match err {
            crate::game::entities::lifecycle::LocalEntityLifecycleError::IdExhausted => {
                Self::ActorIdExhausted
            }
        }
    }
}

/// One immutable authored placement materialized into transient session actor
/// state. It has runtime identity, bounded health derived from the authored
/// Floor 1 combat intent, deterministic solid body, simple chase/patrol/flee/
/// attack AI, and authored telegraphed melee attacks (damage, reach, and
/// counterplay from its first `behavior_ref`). Loot selection remains owned by
/// the generated encounter; the completed floor's single carried reward is
/// materialized separately in the session inventory.
#[derive(Clone, Debug, Eq, PartialEq)]
pub(crate) struct GeneratedExpeditionActorState {
    placement_index: u16,
    tile: TileCoord,
    health: Health,
    enemy_family_ref: String,
    enemy_archetype_id: String,
    role: String,
    behavior_refs: Vec<String>,
    presentation_requirement_ids: Vec<String>,
    ai_tick: u64,
    last_movement_tick: u64,
    stun_ticks_remaining: u32,
    attack_telegraph_ticks: u32,
    facing: Facing,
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
            ai_tick: 0,
            last_movement_tick: 0,
            stun_ticks_remaining: 0,
            attack_telegraph_ticks: 0,
            facing: Facing::Down,
        }
    }

    #[must_use]
    fn behavior_role(&self) -> ActorBehaviorRole {
        ActorBehaviorRole::from_behavior_ref(self.behavior_refs.first().map_or("", |s| s.as_str()))
    }

    /// Reconstitutes a saved actor. The caller must supply the authored
    /// placement strings and a valid saved health state.
    #[must_use]
    pub(crate) fn from_parts(
        placement_index: u16,
        tile: TileCoord,
        health: Health,
        enemy_family_ref: String,
        enemy_archetype_id: String,
        role: String,
        behavior_refs: Vec<String>,
        presentation_requirement_ids: Vec<String>,
        ai_tick: u64,
        last_movement_tick: u64,
        stun_ticks_remaining: u32,
        attack_telegraph_ticks: u32,
        facing: Facing,
    ) -> Self {
        Self {
            placement_index,
            tile,
            health,
            enemy_family_ref,
            enemy_archetype_id,
            role,
            behavior_refs,
            presentation_requirement_ids,
            ai_tick,
            last_movement_tick,
            stun_ticks_remaining,
            attack_telegraph_ticks,
            facing,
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
    stun_ticks_remaining: u32,
    last_movement_tick: u64,
    attack_telegraph_ticks: u32,
    facing: Facing,
}

impl<'a> GeneratedExpeditionActorSnapshot<'a> {
    #[must_use]
    pub const fn id(self) -> LocalEntityId {
        self.id
    }

    #[must_use]
    pub(crate) fn behavior_role(self) -> ActorBehaviorRole {
        ActorBehaviorRole::from_behavior_ref(self.behavior_refs.first().map_or("", |s| s.as_str()))
    }

    #[must_use]
    pub const fn stun_ticks_remaining(self) -> u32 {
        self.stun_ticks_remaining
    }

    #[must_use]
    pub const fn last_movement_tick(self) -> u64 {
        self.last_movement_tick
    }

    #[must_use]
    pub const fn attack_telegraph_ticks(self) -> u32 {
        self.attack_telegraph_ticks
    }

    #[must_use]
    pub const fn facing(self) -> Facing {
        self.facing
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
    last_stand_attacker: Option<LocalEntityId>,
    last_stand_ticks_remaining: u16,
    inventory: &'a ExpeditionInventory,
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

    #[must_use]
    pub fn inventory(self) -> ExpeditionInventorySnapshot<'a> {
        self.inventory.into()
    }

    /// The actor that must be killed to survive a last-stand window. `None`
    /// when the session is not in `LastStand`.
    #[must_use]
    pub const fn last_stand_attacker(self) -> Option<LocalEntityId> {
        self.last_stand_attacker
    }

    /// Remaining ticks in the last-stand window. Zero outside `LastStand`.
    #[must_use]
    pub const fn last_stand_ticks_remaining(self) -> u16 {
        self.last_stand_ticks_remaining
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

    /// The authored Floor 1 reward bound by encounter generation. It becomes
    /// visible to presentation only after the descent is reached; this keeps
    /// the encounter plan authoritative without creating a renderer-owned item
    /// instance.
    #[must_use]
    pub fn floor_one_loot(
        self,
    ) -> Option<&'a crate::generation::dungeons::encounters::GeneratedEncounterLoot> {
        (self.phase == ExpeditionSessionPhase::FloorOneComplete)
            .then(|| self.world.floor_one_encounter())
            .flatten()
            .map(|encounter| encounter.loot())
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
            ExpeditionArea::DungeonFloorTwo => None,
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
            ExpeditionArea::DungeonFloorTwo => Vec::new(),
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
                    stun_ticks_remaining: payload.stun_ticks_remaining,
                    last_movement_tick: payload.last_movement_tick,
                    attack_telegraph_ticks: payload.attack_telegraph_ticks,
                    facing: payload.facing,
                }
            })
            .collect()
    }
}

/// Single-writer transient gameplay state for one generated town-to-dungeon
/// expedition. Its immutable world input contains exact content/generator
/// lineage; this type serializes to a versioned save DTO but does not perform
/// persistence I/O itself.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct GeneratedExpeditionSession {
    tick: u64,
    phase: ExpeditionSessionPhase,
    player: PlayerState,
    player_health: Health,
    player_attack: MeleeAttackState,
    world: GeneratedExpeditionWorld,
    floor_one_actors: LocalEntityRoster<GeneratedExpeditionActorState>,
    /// Identity of the enemy that dealt the fatal blow that opened the current
    /// last-stand window. `None` when not in a last-stand window.
    last_stand_attacker: Option<LocalEntityId>,
    /// Remaining ticks the player has to kill the tagged attacker before the
    /// fatal damage is finalized. Zero while not in a last-stand window.
    last_stand_ticks_remaining: u16,
    /// Counter that gates deterministic slow-mo enemy AI advancement during a
    /// last-stand window. Enemy AI advances only when this reaches
    /// `LAST_STAND_SLOWMO_DIVISOR`, then resets.
    last_stand_slowmo_counter: u8,
    inventory: ExpeditionInventory,
}

/// Derives an actor's maximum health from the authored Floor 1 combat intent
/// when one is present. The enemy's authored behavior cost is compared to half
/// of the encounter difficulty budget (the authored "normal enemy" share when
/// durability is shared across a small pack) and mapped to a small 1..=3
/// durability value. If no combat intent is attached, the actor falls back to
/// `GENERATED_ACTOR_BASE_HEALTH`.
fn generated_actor_maximum_health(
    placement: &crate::generation::dungeons::encounter_population::GeneratedEncounterPlacement,
    combat_intent: Option<&GeneratedDungeonCombatIntent>,
) -> u8 {
    let Some(intent) = combat_intent else {
        return GENERATED_ACTOR_BASE_HEALTH;
    };
    let enemies = intent.enemies();
    let index = usize::from(placement.placement_index().saturating_sub(1));
    let Some(enemy) = enemies.get(index) else {
        return GENERATED_ACTOR_BASE_HEALTH;
    };
    // Defensive: the population and combat intent are generated from the same
    // encounter plan and are ordered identically, but verify the archetype.
    if enemy.enemy_archetype_id() != placement.enemy_archetype_id() {
        return GENERATED_ACTOR_BASE_HEALTH;
    }
    let enemy_cost: u64 = enemy
        .behaviors()
        .iter()
        .map(|b| b.difficulty_cost_micros())
        .sum();
    // Authoring convention: a full "normal enemy" threat consumes half of the
    // encounter's difficulty budget when shared across a small pack. Scale cost
    // vs that share into 1..=3.
    let normal_threat_share = intent.difficulty().budget_micros() / 2;
    if normal_threat_share == 0 {
        return GENERATED_ACTOR_BASE_HEALTH;
    }
    let ratio = enemy_cost.saturating_mul(1000) / normal_threat_share;
    let extra = ((ratio / 400).min(2)) as u8;
    1 + extra
}

impl GeneratedExpeditionSession {
    pub fn new(world: GeneratedExpeditionWorld) -> Result<Self, ExpeditionSessionError> {
        let player = PlayerState::new(player_position_for_tile(
            world.area(ExpeditionArea::OverworldRoute).arrival(),
        )?);
        let mut floor_one_actors = LocalEntityRoster::new();
        if let Some(population) = world.floor_one_population() {
            let combat_intent = world.floor_one_combat_intent();
            for placement in population.placements() {
                let maximum_health = generated_actor_maximum_health(placement, combat_intent);
                floor_one_actors.spawn(GeneratedExpeditionActorState::from_placement(
                    placement,
                    maximum_health,
                ))?;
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
            last_stand_attacker: None,
            last_stand_ticks_remaining: 0,
            last_stand_slowmo_counter: 0,
            inventory: ExpeditionInventory::default(),
        })
    }

    /// Reconstitutes a session from its saved parts. The caller is responsible
    /// for ensuring the supplied world and actor roster match the save identity.
    #[must_use]
    pub(crate) fn from_parts(
        tick: u64,
        phase: ExpeditionSessionPhase,
        player: PlayerState,
        player_health: Health,
        player_attack: MeleeAttackState,
        world: GeneratedExpeditionWorld,
        floor_one_actors: LocalEntityRoster<GeneratedExpeditionActorState>,
        last_stand_attacker: Option<LocalEntityId>,
        last_stand_ticks_remaining: u16,
        last_stand_slowmo_counter: u8,
        inventory: ExpeditionInventory,
    ) -> Self {
        Self {
            tick,
            phase,
            player,
            player_health,
            player_attack,
            world,
            floor_one_actors,
            last_stand_attacker,
            last_stand_ticks_remaining,
            last_stand_slowmo_counter,
            inventory,
        }
    }

    /// Produces the versioned v1 save DTO for this session.
    #[must_use]
    pub fn to_save_dto(&self) -> ExpeditionSessionSave {
        let actors = self
            .floor_one_actors
            .iter()
            .map(|actor| {
                let payload = actor.payload();
                ActorSaveState {
                    id: actor.id().value(),
                    placement_index: payload.placement_index,
                    tile: payload.tile,
                    health_current: payload.health.snapshot().current(),
                    health_maximum: payload.health.snapshot().maximum(),
                    health_invulnerability: payload.health.snapshot().invulnerability_ticks(),
                    ai_tick: payload.ai_tick,
                    last_movement_tick: payload.last_movement_tick,
                    stun_ticks_remaining: payload.stun_ticks_remaining,
                    attack_telegraph_ticks: payload.attack_telegraph_ticks,
                    facing: payload.facing,
                }
            })
            .collect();

        ExpeditionSessionSave::new(
            self.world.master_seed(),
            self.world.region_slot(),
            self.world.visual_requirement_id().to_owned(),
            self.world.lineage().clone(),
            self.phase,
            self.tick,
            self.player.position(),
            self.player.facing(),
            self.player_health.snapshot().current(),
            self.player_health.snapshot().maximum(),
            self.player_health.snapshot().invulnerability_ticks(),
            self.player_attack.cooldown_ticks(),
            self.player_attack.flash_ticks(),
            self.player_attack.combo_count(),
            self.player_attack.combo_window_ticks(),
            self.last_stand_attacker
                .map(LocalEntityId::value)
                .unwrap_or(0),
            self.last_stand_ticks_remaining,
            self.last_stand_slowmo_counter,
            self.inventory.item_definition_id().map(str::to_owned),
            self.inventory.category().map(str::to_owned),
            self.inventory.rarity_ref().map(str::to_owned),
            actors,
        )
    }

    #[must_use]
    pub const fn tick(&self) -> u64 {
        self.tick
    }

    /// Consumes one device-free action snapshot, resolves X-then-Y semantic
    /// tile collision, crosses to Floor 1 at the town route objective, and
    /// continues to the optional second floor at the first descent.
    pub fn advance(
        &mut self,
        actions: ActionState,
    ) -> Result<ExpeditionAdvance, ExpeditionSessionError> {
        let mut outcome = ExpeditionAdvance::default();
        if self.phase == ExpeditionSessionPhase::PlayerDefeated || !self.player_health.is_alive() {
            self.phase = ExpeditionSessionPhase::PlayerDefeated;
            self.player_attack = MeleeAttackState::default();
            self.last_stand_attacker = None;
            self.last_stand_ticks_remaining = 0;
            self.last_stand_slowmo_counter = 0;
        } else if self.phase == ExpeditionSessionPhase::LastStand {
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

            if self.phase == ExpeditionSessionPhase::LastStand {
                // Slow-motion: enemy AI advances at one quarter normal speed
                // while the player keeps full per-tick control.
                self.last_stand_slowmo_counter = self.last_stand_slowmo_counter.saturating_add(1);
                if self.last_stand_slowmo_counter >= LAST_STAND_SLOWMO_DIVISOR {
                    self.last_stand_slowmo_counter = 0;
                    self.resolve_actor_ai_and_movement()?;
                }

                self.last_stand_ticks_remaining = self.last_stand_ticks_remaining.saturating_sub(1);
                if self.last_stand_ticks_remaining == 0 {
                    // Revenge window expired. The fatal blow lands, clearing
                    // the attacker identity so the session transitions cleanly
                    // to PlayerDefeated.
                    self.player_health.set_current(0);
                    self.last_stand_attacker = None;
                }
            } else {
                // A revenge kill resolved the window; the rest of the tick is
                // a normal Floor 1 combat tick.
                self.resolve_actor_ai_and_movement()?;
                self.resolve_area_objective(&mut outcome)?;
            }

            if !self.player_health.is_alive() {
                self.phase = ExpeditionSessionPhase::PlayerDefeated;
                self.player_attack = MeleeAttackState::default();
                self.last_stand_attacker = None;
                self.last_stand_ticks_remaining = 0;
                self.last_stand_slowmo_counter = 0;
                outcome.player_defeated = true;
            }
        } else if !matches!(
            self.phase,
            ExpeditionSessionPhase::FloorOneComplete | ExpeditionSessionPhase::FloorTwoComplete
        ) {
            self.player_health.advance_tick();
            self.player_attack.advance_tick();
            if actions.was_pressed(crate::input::SemanticAction::UseItem)
                && self.player_health.snapshot().current() < self.player_health.snapshot().maximum()
                && self.inventory.consume_if_usable()
            {
                self.player_health
                    .set_current(self.player_health.snapshot().maximum());
                outcome.used_inventory_item = true;
            }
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
            self.resolve_actor_ai_and_movement()?;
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
            last_stand_attacker: self.last_stand_attacker,
            last_stand_ticks_remaining: self.last_stand_ticks_remaining,
            inventory: &self.inventory,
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
        if !self.phase.is_exploration_active() {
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
                if self.world.has_floor_two() {
                    if let Some(encounter) = self.world.floor_one_encounter() {
                        self.inventory.collect(encounter.loot());
                    }
                    self.phase = ExpeditionSessionPhase::ExploringDungeonFloorTwo;
                    self.player
                        .set_position(player_position_for_tile(self.current_layout().arrival())?);
                    outcome.reached_floor_one_descent = true;
                    outcome.transitioned_to_floor_two = true;
                } else {
                    if let Some(encounter) = self.world.floor_one_encounter() {
                        self.inventory.collect(encounter.loot());
                    }
                    self.phase = ExpeditionSessionPhase::FloorOneComplete;
                    self.player_attack = MeleeAttackState::default();
                    outcome.reached_floor_one_descent = true;
                }
            }
            ExpeditionSessionPhase::ExploringDungeonFloorTwo => {
                self.phase = ExpeditionSessionPhase::FloorTwoComplete;
                self.player_attack = MeleeAttackState::default();
            }
            ExpeditionSessionPhase::FloorOneComplete
            | ExpeditionSessionPhase::FloorTwoComplete
            | ExpeditionSessionPhase::PlayerDefeated
            | ExpeditionSessionPhase::LastStand => {}
        }
        Ok(())
    }

    fn resolve_melee_strike(&mut self, strike: MeleeStrike) -> Result<(), ExpeditionSessionError> {
        if !self.phase.is_floor_one_combat_active() {
            return Ok(());
        }
        let player_tile = PlayerState::collision_anchor_tile_at(self.player.position());
        let mut hit_actor_id = None;
        let mut hit_actor_tile = None;
        for actor in self.floor_one_actors.iter() {
            let hurtbox = Hurtbox::new(actor_body_for_tile(actor.payload().tile)?);
            if hurtbox.is_hit_by(strike.hitbox()) {
                hit_actor_id = Some(actor.id());
                hit_actor_tile = Some(actor.payload().tile);
                break;
            }
        }
        let Some(hit_actor_id) = hit_actor_id else {
            self.player_attack.clear_combo();
            return Ok(());
        };
        let Some(hit_actor_tile) = hit_actor_tile else {
            self.player_attack.clear_combo();
            return Ok(());
        };

        let is_combo = strike.is_combo();
        let damage = if is_combo {
            MELEE_DAMAGE + MELEE_COMBO_BONUS_DAMAGE
        } else {
            MELEE_DAMAGE
        };
        let knockback_tiles = if is_combo {
            MELEE_COMBO_KNOCKBACK_TILES
        } else {
            GENERATED_PLAYER_MELEE_KNOCKBACK_TILES
        };

        let push_tile = if let Some(player_tile) = player_tile {
            self.knockback_target_for_actor(
                hit_actor_tile,
                player_tile,
                hit_actor_id,
                knockback_tiles,
            )?
        } else {
            None
        };

        let actor = self
            .floor_one_actors
            .get_mut(hit_actor_id)
            .expect("active generated actor remained present during one deterministic tick");
        actor.health.receive_damage(damage, 0);

        // Stun actor on melee hit - provides window for player to move through.
        // Cancel any pending attack wind-up.
        actor.stun_ticks_remaining = GENERATED_ACTOR_MELEE_STUN_TICKS;
        actor.attack_telegraph_ticks = 0;

        // Knock the actor back one tile directly away from the player, as long
        // as the destination is a walkable floor tile. This keeps the player
        // from being pinned inside an actor body while still respecting walls.
        // Combo hits push two tiles for stronger spacing.
        if let Some(push_tile) = push_tile {
            actor.tile = push_tile;
            actor.facing = facing_toward(hit_actor_tile, push_tile);
        }

        if !actor.health.is_alive() {
            self.floor_one_actors.despawn(hit_actor_id);
            self.on_actor_removed(hit_actor_id);
        }

        self.player_attack.on_hit(is_combo);
        Ok(())
    }

    /// Transitions into the last-stand slow-motion window. The player is held
    /// at 1 HP and the target attacker is tagged for revenge.
    fn enter_last_stand(&mut self, attacker_id: LocalEntityId) {
        self.phase = ExpeditionSessionPhase::LastStand;
        self.last_stand_attacker = Some(attacker_id);
        self.last_stand_ticks_remaining = LAST_STAND_WINDOW_TICKS;
        self.last_stand_slowmo_counter = 0;
        self.player_health.set_current(LAST_STAND_SURVIVAL_HEALTH);
        self.player_health
            .set_invulnerability_ticks(LAST_STAND_WINDOW_TICKS);
    }

    /// Resolves a successful last-stand revenge: the tagged attacker has been
    /// killed. The player survives at 1 HP, temporary invulnerability is
    /// cleared, and normal Floor 1 combat resumes.
    fn resolve_last_stand_survival(&mut self) {
        self.player_health.set_current(LAST_STAND_SURVIVAL_HEALTH);
        self.player_health.set_invulnerability_ticks(0);
        self.last_stand_attacker = None;
        self.last_stand_ticks_remaining = 0;
        self.last_stand_slowmo_counter = 0;
        self.phase = ExpeditionSessionPhase::ExploringDungeonFloorOne;
    }

    /// Hook called whenever an actor is removed. If that actor is the current
    /// last-stand target, the player has earned the survival window.
    fn on_actor_removed(&mut self, id: LocalEntityId) {
        if self.phase == ExpeditionSessionPhase::LastStand && self.last_stand_attacker == Some(id) {
            self.resolve_last_stand_survival();
        }
    }

    fn knockback_target_for_actor(
        &self,
        mut actor_tile: TileCoord,
        player_tile: TileCoord,
        actor_id: LocalEntityId,
        knockback_tiles: i32,
    ) -> Result<Option<TileCoord>, ExpeditionSessionError> {
        let mut moved = false;
        for _ in 0..knockback_tiles {
            let dx = actor_tile.x() - player_tile.x();
            let dy = actor_tile.y() - player_tile.y();
            if dx == 0 && dy == 0 {
                return Ok(None);
            }
            let pushed = if dx.abs() >= dy.abs() {
                TileCoord::new(actor_tile.x() + dx.signum(), actor_tile.y())
            } else {
                TileCoord::new(actor_tile.x(), actor_tile.y() + dy.signum())
            };
            if !self.is_tile_walkable_for_actor(pushed, actor_id)? {
                // The first un-walkable tile stops the knockback short, keeping
                // whatever distance was already covered.
                return Ok(if moved { Some(actor_tile) } else { None });
            }
            actor_tile = pushed;
            moved = true;
        }
        Ok(Some(actor_tile))
    }

    fn resolve_actor_ai_and_movement(&mut self) -> Result<(), ExpeditionSessionError> {
        if !self.phase.is_floor_one_combat_active() {
            return Ok(());
        }

        let player_tile = PlayerState::collision_anchor_tile_at(self.player.position());
        let Some(player_tile) = player_tile else {
            return Ok(());
        };
        let objective_tile = self.current_layout().objective();

        // Pass 1: decrement stun/telegraph and commit attacks that finish
        // winding up this tick. Stun cancels a pending wind-up. When an attack
        // commits, its swing sweeps a straight line of tiles between the
        // attacker and the player; anything on that line takes the hit,
        // including *other* enemies (friendly fire / infighting).
        let actor_ids: Vec<_> = self.floor_one_actors.iter().map(|a| a.id()).collect();
        for actor_id in actor_ids {
            let (attacker_tile, damage, reach, committed) = {
                let Some(actor) = self.floor_one_actors.get_mut(actor_id) else {
                    continue;
                };
                if actor.stun_ticks_remaining > 0 {
                    actor.stun_ticks_remaining = actor.stun_ticks_remaining.saturating_sub(1);
                    actor.attack_telegraph_ticks = 0;
                    continue;
                }
                if actor.attack_telegraph_ticks == 0 {
                    continue;
                }
                actor.attack_telegraph_ticks = actor.attack_telegraph_ticks.saturating_sub(1);
                let committed = actor.attack_telegraph_ticks == 0;
                let behavior = actor.behavior_role();
                (
                    actor.tile,
                    behavior.melee_damage(),
                    behavior.melee_reach_tiles(),
                    committed,
                )
            };
            if !committed {
                continue;
            }

            let swing_tiles = enemy_swing_tiles(
                attacker_tile,
                player_tile,
                reach,
                self.current_layout().tiles(),
            );

            // The player is hit only when the visible cardinal swing reaches
            // the player's tile. Diagonal and wall-blocked targets stay safe.
            let player_hit = attacker_tile == player_tile || swing_tiles.contains(&player_tile);
            if player_hit {
                let fatal = u16::from(self.player_health.snapshot().current()) <= u16::from(damage)
                    && self.player_health.snapshot().invulnerability_ticks() == 0
                    && self.player_health.is_alive();
                if fatal && self.phase != ExpeditionSessionPhase::LastStand {
                    self.enter_last_stand(actor_id);
                } else {
                    self.player_health
                        .receive_damage(damage, GENERATED_PLAYER_CONTACT_IMMUNITY_TICKS);
                }
                if let Some(actor) = self.floor_one_actors.get_mut(actor_id) {
                    actor.stun_ticks_remaining = GENERATED_ACTOR_MELEE_COOLDOWN_TICKS;
                    actor.last_movement_tick = self.tick;
                    actor.facing = facing_toward(actor.tile, player_tile);
                }
            }

            // Friendly fire: every *other* enemy standing on the swing line
            // eats the same hit. Stops on the tile that connects with the
            // player so the sweep can't reach further than its intended reach.
            let victim_ids: Vec<LocalEntityId> = self
                .floor_one_actors
                .iter()
                .filter(|entry| entry.id() != actor_id)
                .filter(|entry| swing_tiles.contains(&entry.payload().tile))
                .map(|entry| entry.id())
                .collect();
            for victim_id in victim_ids {
                if let Some(victim) = self.floor_one_actors.get_mut(victim_id) {
                    victim.health.receive_damage(damage, 0);
                    victim.stun_ticks_remaining = GENERATED_ACTOR_MELEE_STUN_TICKS;
                    victim.attack_telegraph_ticks = 0;
                }
            }

            // Despawn any actor whose friendly-fire hit finished them off.
            let dead: Vec<LocalEntityId> = self
                .floor_one_actors
                .iter()
                .filter(|entry| !entry.payload().health.is_alive())
                .map(|entry| entry.id())
                .collect();
            for id in dead {
                self.floor_one_actors.despawn(id);
                self.on_actor_removed(id);
            }
        }

        // Pass 2: collect new telegraph and movement decisions. Telegraphing
        // or stunned actors are locked and cannot move.
        let mut actor_movements: Vec<(LocalEntityId, TileCoord)> = Vec::new();
        let mut actor_telegraphs: Vec<LocalEntityId> = Vec::new();
        let mut reserved_destinations = BTreeSet::new();

        for actor in self.floor_one_actors.iter() {
            let actor_state = actor.payload();

            if actor_state.stun_ticks_remaining > 0 || actor_state.attack_telegraph_ticks > 0 {
                continue;
            }

            let behavior = actor_state.behavior_role();

            // Simple chase/patrol AI: update every N ticks
            let should_update = (self.tick - actor_state.last_movement_tick)
                >= GENERATED_ACTOR_AI_UPDATE_INTERVAL_TICKS;
            if !should_update {
                continue;
            }

            let manhattan_distance = (player_tile.x() - actor_state.tile.x()).abs()
                + (player_tile.y() - actor_state.tile.y()).abs();
            let chase_range = behavior.chase_range_tiles();
            let flee_threshold = behavior.flee_health_threshold();

            // When within melee range and not fleeing, telegraph an attack
            // instead of stepping. The telegraph gives the player a readable
            // wind-up before damage is applied.
            if manhattan_distance <= behavior.melee_reach_tiles()
                && manhattan_distance <= chase_range
                && actor_state.health.snapshot().current() > flee_threshold
            {
                actor_telegraphs.push(actor.id());
                continue;
            }

            let target_tile = if manhattan_distance > chase_range {
                self.patrol_target_tile(actor.id(), actor_state)?
            } else if actor_state.health.snapshot().current() <= flee_threshold {
                self.flee_target_tile(actor.id(), actor_state, player_tile)?
            } else if behavior.patrol_when_player_in_chase_range() {
                // Bait and counter: hold position (patrol/anchor) until the
                // player enters melee range, then telegraph.
                self.patrol_target_tile(actor.id(), actor_state)?
            } else if behavior.target_is_objective() {
                // Route denial: move to block the dungeon descent route.
                Some(step_toward(actor_state.tile, objective_tile))
            } else {
                let mut chase = self.chase_target_tile(actor_state, player_tile);
                if behavior.prefers_flank() {
                    if let Some(flank) =
                        self.flank_target_tile(actor.id(), actor_state, player_tile, chase)?
                    {
                        chase = Some(flank);
                    }
                }
                chase
            };

            let Some(target_tile) = target_tile else {
                continue;
            };

            if !self.is_tile_walkable_for_actor(target_tile, actor.id())?
                || !reserved_destinations.insert(target_tile)
            {
                continue;
            };

            // Check if actor body would collide with or cross the player body.
            // A tile step is discrete, so the whole swept region between the
            // current and target bodies must stay clear of the player.
            let actor_current = actor_body_for_tile(actor_state.tile)?;
            let actor_would_be = actor_body_for_tile(target_tile)?;
            let swept = swept_body(actor_current, actor_would_be)?;
            let player_bounds = PlayerState::collision_box_at(self.player.position())
                .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
            if !swept.overlaps(player_bounds) {
                actor_movements.push((actor.id(), target_tile));
            }
        }

        // Pass 3: apply new telegraphs and movements.
        for actor_id in actor_telegraphs {
            if let Some(actor) = self.floor_one_actors.get_mut(actor_id) {
                let behavior = actor.behavior_role();
                actor.attack_telegraph_ticks = behavior.melee_telegraph_ticks();
                actor.facing = facing_toward(actor.tile, player_tile);
            }
        }

        for (actor_id, new_tile) in actor_movements {
            if let Some(actor) = self.floor_one_actors.get_mut(actor_id) {
                actor.facing = facing_toward(actor.tile, new_tile);
                actor.tile = new_tile;
                actor.ai_tick = actor.ai_tick.wrapping_add(1);
                actor.last_movement_tick = self.tick;
            }
        }

        Ok(())
    }

    fn is_tile_walkable_for_actor(
        &self,
        tile: TileCoord,
        actor_id: LocalEntityId,
    ) -> Result<bool, ExpeditionSessionError> {
        // Check if tile is a floor tile
        let tiles = self.current_layout().tiles();
        if tiles.tile_kind(tile) != Some(TileKind::Floor) {
            return Ok(false);
        }

        // Allow moving toward player tile - body collision will stop actual overlap
        // This allows actors to get close enough for contact damage

        // Check if another actor is on this tile
        for actor in self.floor_one_actors.iter() {
            if actor.id() != actor_id && actor.payload().tile == tile {
                return Ok(false);
            }
        }

        Ok(true)
    }

    fn chase_target_tile(
        &self,
        actor: &GeneratedExpeditionActorState,
        player_tile: TileCoord,
    ) -> Option<TileCoord> {
        if player_tile.x() != actor.tile.x() {
            let dx = if player_tile.x() > actor.tile.x() {
                1
            } else {
                -1
            };
            Some(TileCoord::new(actor.tile.x() + dx, actor.tile.y()))
        } else if player_tile.y() != actor.tile.y() {
            let dy = if player_tile.y() > actor.tile.y() {
                1
            } else {
                -1
            };
            Some(TileCoord::new(actor.tile.x(), actor.tile.y() + dy))
        } else {
            None
        }
    }

    fn flee_target_tile(
        &self,
        actor_id: LocalEntityId,
        actor: &GeneratedExpeditionActorState,
        player_tile: TileCoord,
    ) -> Result<Option<TileCoord>, ExpeditionSessionError> {
        let dx = player_tile.x() - actor.tile.x();
        let dy = player_tile.y() - actor.tile.y();

        // If the player is on the same tile, no flight is possible this tick.
        if dx == 0 && dy == 0 {
            return Ok(None);
        }

        // Try to step away along each axis, preferring the axis with the
        // larger separation first. A perpendicular away step still increases
        // Manhattan distance by 1 and lets the actor escape a corner.
        let mut candidates = Vec::with_capacity(4);
        if dx != 0 {
            candidates.push(TileCoord::new(actor.tile.x() - dx.signum(), actor.tile.y()));
        }
        if dy != 0 {
            candidates.push(TileCoord::new(actor.tile.x(), actor.tile.y() - dy.signum()));
        }

        for candidate in candidates {
            if self.is_tile_walkable_for_actor(candidate, actor_id)? {
                return Ok(Some(candidate));
            }
        }

        Ok(None)
    }

    fn patrol_target_tile(
        &self,
        actor_id: LocalEntityId,
        actor: &GeneratedExpeditionActorState,
    ) -> Result<Option<TileCoord>, ExpeditionSessionError> {
        let Some(anchor) = self.actor_anchor_tile(actor) else {
            return Ok(None);
        };

        let patrol_point = self.determine_patrol_point(actor_id, actor, anchor)?;

        if actor.tile == anchor {
            Ok(patrol_point)
        } else if Some(actor.tile) == patrol_point {
            Ok(Some(anchor))
        } else {
            Ok(Some(step_toward(actor.tile, anchor)))
        }
    }

    fn actor_anchor_tile(&self, actor: &GeneratedExpeditionActorState) -> Option<TileCoord> {
        self.world.floor_one_population().and_then(|population| {
            population
                .placements()
                .iter()
                .find(|placement| placement.placement_index() == actor.placement_index)
                .map(|placement| placement.tile())
        })
    }

    fn determine_patrol_point(
        &self,
        actor_id: LocalEntityId,
        actor: &GeneratedExpeditionActorState,
        anchor: TileCoord,
    ) -> Result<Option<TileCoord>, ExpeditionSessionError> {
        const OFFSETS: [(i32, i32); 4] = [(1, 0), (0, 1), (-1, 0), (0, -1)];
        let start = (actor.placement_index as usize) % OFFSETS.len();
        for i in 0..OFFSETS.len() {
            let (dx, dy) = OFFSETS[(start + i) % OFFSETS.len()];
            let candidate = TileCoord::new(anchor.x() + dx, anchor.y() + dy);
            if self.is_tile_walkable_for_actor(candidate, actor_id)? {
                return Ok(Some(candidate));
            }
        }
        Ok(None)
    }

    fn flank_target_tile(
        &self,
        actor_id: LocalEntityId,
        actor: &GeneratedExpeditionActorState,
        player_tile: TileCoord,
        chase: Option<TileCoord>,
    ) -> Result<Option<TileCoord>, ExpeditionSessionError> {
        let Some(chase) = chase else {
            return Ok(None);
        };

        // If already aligned cardinally, no diagonal flank is possible.
        let dx = player_tile.x() - actor.tile.x();
        let dy = player_tile.y() - actor.tile.y();
        if dx == 0 || dy == 0 {
            return Ok(None);
        }

        // Try a step along the shorter axis first, which closes from the side
        // instead of head-on. If that tile is not walkable, fall back to the
        // ordinary chase step.
        let flank = if dx.unsigned_abs() > dy.unsigned_abs() {
            TileCoord::new(actor.tile.x(), actor.tile.y() + dy.signum())
        } else {
            TileCoord::new(actor.tile.x() + dx.signum(), actor.tile.y())
        };

        if flank == chase {
            return Ok(None);
        }

        if self.is_tile_walkable_for_actor(flank, actor_id)? {
            Ok(Some(flank))
        } else {
            Ok(None)
        }
    }

    /// Transitions the session straight to Floor 1 and places the player on
    /// the dungeon arrival tile. Used by the Playable Combat Slice entry point.
    pub fn start_combat_slice(&mut self) -> Result<(), ExpeditionSessionError> {
        self.phase = ExpeditionSessionPhase::ExploringDungeonFloorOne;
        self.player
            .set_position(player_position_for_tile(self.current_layout().arrival())?);
        Ok(())
    }

    /// Restarts the Floor 1 combat slice from the same generated world. Used
    /// by the graphical test room retry flow.
    pub fn restart_combat_slice(&mut self) -> Result<(), ExpeditionSessionError> {
        let mut fresh = Self::new(self.world.clone())?;
        fresh.start_combat_slice()?;
        *self = fresh;
        Ok(())
    }

    /// Starts a new run over the same deterministic generated world after a
    /// completed expedition. The world identity and authored encounter stay
    /// fixed, while transient player, actor, and progression state reset.
    pub fn restart_expedition(&mut self) -> Result<(), ExpeditionSessionError> {
        *self = Self::new(self.world.clone())?;
        Ok(())
    }

    fn resolve_actor_contact(&mut self) -> Result<(), ExpeditionSessionError> {
        if !self.phase.is_floor_one_combat_active() {
            return Ok(());
        }

        let player_bounds = PlayerState::collision_box_at(self.player.position())
            .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
        let player_tile = PlayerState::collision_anchor_tile_at(self.player.position());

        let mut triggered_actor: Option<LocalEntityId> = None;
        for actor in self.floor_one_actors.iter() {
            let actor_state = actor.payload();
            if actor_state.attack_telegraph_ticks > 0 || actor_state.stun_ticks_remaining > 0 {
                continue;
            }

            let contact_box = actor_contact_box_for_tile(actor_state.tile)?;
            if contact_box.overlaps(player_bounds) {
                triggered_actor = Some(actor.id());
                break;
            }
        }

        if let (Some(actor_id), Some(player_tile)) = (triggered_actor, player_tile) {
            if let Some(actor) = self.floor_one_actors.get_mut(actor_id) {
                let behavior = actor.behavior_role();
                actor.attack_telegraph_ticks = behavior.melee_telegraph_ticks();
                actor.facing = facing_toward(actor.tile, player_tile);
            }
        }

        Ok(())
    }

    fn current_layout(&self) -> &ExpeditionAreaLayout {
        self.world.area(self.phase.active_area())
    }
}

fn step_toward(current: TileCoord, target: TileCoord) -> TileCoord {
    let dx = (target.x() - current.x()).signum();
    let dy = (target.y() - current.y()).signum();
    if dx != 0 {
        TileCoord::new(current.x() + dx, current.y())
    } else if dy != 0 {
        TileCoord::new(current.x(), current.y() + dy)
    } else {
        current
    }
}

/// Tiles a committed enemy melee swing sweeps through. The swing steps one
/// tile at a time from the attacker toward the player along the dominant axis
/// and continues until it either reaches the player's tile or covers `reach`
/// tiles. Solid tiles stop the sweep, and the attacker's own tile is never in
/// the result.
fn enemy_swing_tiles(
    attacker_tile: TileCoord,
    player_tile: TileCoord,
    reach: i32,
    tiles: &TileGrid,
) -> Vec<TileCoord> {
    if reach <= 0 {
        return Vec::new();
    }
    let dx = player_tile.x() - attacker_tile.x();
    let dy = player_tile.y() - attacker_tile.y();
    if dx == 0 && dy == 0 {
        return Vec::new();
    }
    let (step_x, step_y) = if dx.abs() >= dy.abs() {
        (dx.signum(), 0)
    } else {
        (0, dy.signum())
    };
    let mut swing_tiles = Vec::with_capacity(reach as usize);
    let mut cursor = attacker_tile;
    for _ in 0..reach {
        cursor = TileCoord::new(cursor.x() + step_x, cursor.y() + step_y);
        if tiles.tile_kind(cursor) != Some(TileKind::Floor) {
            break;
        }
        swing_tiles.push(cursor);
        if cursor == player_tile {
            break;
        }
    }
    swing_tiles
}

fn facing_toward(current: TileCoord, target: TileCoord) -> Facing {
    let dx = target.x() - current.x();
    let dy = target.y() - current.y();
    if dx == 0 && dy == 0 {
        return Facing::Down;
    }
    if dx.abs() >= dy.abs() {
        if dx > 0 { Facing::Right } else { Facing::Left }
    } else if dy > 0 {
        Facing::Down
    } else {
        Facing::Up
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        game::player::abilities::MELEE_COOLDOWN_TICKS,
        generation::master_seed::MasterSeed,
        input::SemanticAction,
        world::{tiles::TileKind, world_state::ExpeditionGenerationLineage},
    };

    #[test]
    fn generated_floor_one_actor_can_be_defeated_by_player_melee() {
        let mut session = floor_one_session_with_actor(1);
        // Walk right until the actor body blocks the player, so the strike is
        // in melee reach and the player faces the actor.
        for _ in 0..16 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("approach tick succeeds");
        }
        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("melee tick succeeds");
        assert_eq!(session.snapshot().active_floor_actors().len(), 0);
    }

    #[test]
    fn generated_floor_one_actor_body_blocks_direct_player_movement() {
        let mut session = floor_one_session_with_actor(3);
        for _ in 0..24 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("blocked movement tick succeeds");
        }
        let actor_tile = session.snapshot().active_floor_actors()[0].tile();
        assert_eq!(actor_tile, TileCoord::new(4, 3));
        // The player must stop against the actor body: its collision box may
        // touch but never overlap or pass the actor's solid body.
        let player_bounds = PlayerState::collision_box_at(session.snapshot().player().position())
            .expect("player collision box");
        let actor_bounds = actor_body_for_tile(actor_tile).expect("actor body");
        assert!(!player_bounds.overlaps(actor_bounds));
        assert!(
            player_bounds.origin().x_units() + player_bounds.width_units()
                <= actor_bounds.origin().x_units()
        );
    }

    #[test]
    fn generated_floor_one_actor_faces_toward_player_when_attacking() {
        let mut session = floor_one_session_with_actor(3);

        // Wait for the first AI update. The player starts two tiles left of
        // the actor, well within the actor's melee range, so it will strike
        // and face the player.
        for _ in 0..25 {
            session.advance(ActionState::default()).expect("tick");
        }

        let actor = session.snapshot().active_floor_actors()[0];
        assert_eq!(actor.facing(), Facing::Left, "actor should face the player");
    }

    #[test]
    fn generated_floor_one_actor_chases_player_within_range() {
        let mut session = floor_one_session_with_actor(3);
        let initial_actor_tile = session.snapshot().active_floor_actors()[0].tile();

        // Move player away
        for _ in 0..32 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveLeft]))
                .expect("movement succeeds");
        }

        // Wait for AI to move actor (AI updates every 20 ticks)
        for _ in 0..25 {
            session
                .advance(ActionState::from_held([]))
                .expect("AI tick");
        }

        let final_actor_tile = session.snapshot().active_floor_actors()[0].tile();
        assert_ne!(
            initial_actor_tile, final_actor_tile,
            "Actor should have chased player"
        );

        // Actor should have moved toward player (left/west)
        assert!(
            final_actor_tile.x() < initial_actor_tile.x(),
            "Actor should move toward player"
        );
    }

    #[test]
    fn enemy_swing_is_cardinal_and_stops_at_walls() {
        let mut grid = boxed_floor_grid();
        assert!(grid.set_tile_kind(TileCoord::new(3, 2), TileKind::Wall));

        let diagonal = enemy_swing_tiles(TileCoord::new(2, 2), TileCoord::new(3, 3), 2, &grid);
        assert!(!diagonal.contains(&TileCoord::new(3, 3)));

        let blocked = enemy_swing_tiles(TileCoord::new(2, 2), TileCoord::new(4, 2), 3, &grid);
        assert!(blocked.is_empty());
    }

    #[test]
    fn generated_floor_one_actor_flees_when_health_is_low() {
        // Use 4 HP so the second attack (which falls inside the combo window)
        // brings the actor to the flee threshold of 1 instead of defeating it.
        let mut session = floor_one_session_with_actor(4);

        // Walk the player to the left of the actor and in melee reach.
        // Eight ticks at cardinal speed reaches the next tile without entering
        // the actor's body, so the collision anchor stays in the player tile.
        for _ in 0..8 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("approach tick succeeds");
        }

        assert_eq!(
            session.snapshot().player_tile(),
            Some(TileCoord::new(3, 3)),
            "player should stop just left of the actor"
        );

        // First melee hit from (3,3) knocks the actor from (4,3) to (5,3).
        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("first attack tick succeeds");

        for _ in 0..MELEE_COOLDOWN_TICKS.into() {
            session
                .advance(ActionState::from_held([]))
                .expect("cooldown tick succeeds");
        }

        // Step in so the second swing can reach the pushed-back actor.
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(4, 3)).expect("player position"));
        session.player.set_facing(Facing::Right);

        // Second melee hit from (4,3) brings health to the flee threshold of 1.
        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("second attack tick succeeds");

        assert_eq!(
            session.snapshot().active_floor_actors()[0]
                .health()
                .current(),
            1,
            "actor should be at the flee health threshold"
        );

        // Wait for the stun to expire and at least one AI update.
        for _ in 0..45 {
            session
                .advance(ActionState::from_held([]))
                .expect("wait tick succeeds");
        }

        let player_tile = session.snapshot().player_tile().expect("player has tile");
        let actor_tile = session.snapshot().active_floor_actors()[0].tile();

        // Player is left of the actor; the low-health actor should have fled right.
        assert!(
            actor_tile.x() > player_tile.x(),
            "actor at {actor_tile:?} should have fled to the right of player at {player_tile:?}"
        );
    }

    #[test]
    fn generated_floor_one_actor_hits_player_when_in_melee_range() {
        let mut session = floor_one_session_with_actor(3);
        let actor_id = session.floor_one_actors.iter().next().unwrap().id();

        // Place the actor two tiles east of the player, outside contact range but
        // inside its two-tile melee reach. The player does not move.
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(3, 3)).expect("player position"));
        session
            .floor_one_actors
            .get_mut(actor_id)
            .expect("actor exists")
            .tile = TileCoord::new(5, 3);

        // The actor telegraphs before it strikes. It starts the telegraph on
        // its first AI update in range and lands the hit 10 ticks later.
        for _ in 0..21 {
            session
                .advance(ActionState::from_held([]))
                .expect("start telegraph");
        }
        assert!(
            session.snapshot().active_floor_actors()[0].attack_telegraph_ticks() > 0,
            "actor should be telegraphing before the first strike"
        );

        for _ in 0..10 {
            session
                .advance(ActionState::from_held([]))
                .expect("wait for first strike");
        }
        assert_eq!(
            session.snapshot().player_health().current(),
            3,
            "actor melee should apply when in range"
        );

        // Wait for the next applicable attack (cooldown + player immunity).
        for _ in 0..30 {
            session
                .advance(ActionState::from_held([]))
                .expect("wait for second attack");
        }
        assert_eq!(
            session.snapshot().player_health().current(),
            2,
            "actor melee should repeat on its schedule"
        );
    }

    #[test]
    fn generated_floor_one_actor_contact_starts_attack_telegraph() {
        let grid = boxed_floor_grid();
        let world = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x30; 32]),
            1,
            "visual-v1".to_owned(),
            ExpeditionGenerationLineage::new(
                "content-v1".to_owned(),
                "slice-v1".to_owned(),
                "expedition-v1".to_owned(),
                "dungeon-v1".to_owned(),
            ),
            grid.clone(),
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
            grid,
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
        )
        .expect("valid bounded world");
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");
        session.phase = ExpeditionSessionPhase::ExploringDungeonFloorOne;
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(3, 3)).expect("player position"));

        // Place actor on same tile as player so contact boxes overlap.
        session
            .floor_one_actors
            .spawn(GeneratedExpeditionActorState {
                placement_index: 1,
                tile: TileCoord::new(3, 3),
                health: Health::new(3).expect("test actor health is non-zero"),
                enemy_family_ref: "family.test".to_owned(),
                enemy_archetype_id: "enemy.test".to_owned(),
                role: "frontline".to_owned(),
                behavior_refs: vec!["behavior.test".to_owned()],
                presentation_requirement_ids: vec!["presentation.test".to_owned()],
                ai_tick: 0,
                last_movement_tick: 0,
                stun_ticks_remaining: 0,
                attack_telegraph_ticks: 0,
                facing: Facing::Down,
            })
            .expect("test actor id allocates");

        let starting_health = session.snapshot().player_health().current();
        session
            .advance(ActionState::default())
            .expect("contact starts telegraph");

        assert!(
            session.snapshot().active_floor_actors()[0].attack_telegraph_ticks() > 0,
            "contacting an actor should begin its attack telegraph"
        );
        assert_eq!(
            session.snapshot().player_health().current(),
            starting_health,
            "contact no longer deals immediate damage"
        );

        // Wait for the telegraph to resolve.
        for _ in 0..10 {
            session
                .advance(ActionState::default())
                .expect("telegraph tick");
        }
        assert!(
            session.snapshot().player_health().current() < starting_health,
            "player should take damage after the telegraph resolves"
        );
    }

    #[test]
    fn per_behavior_telegraph_ticks_vary_by_role() {
        let grid = boxed_floor_grid();
        let world = GeneratedExpeditionWorld::new(
            MasterSeed::from_bytes([0x40; 32]),
            1,
            "visual-v1".to_owned(),
            ExpeditionGenerationLineage::new(
                "content-v1".to_owned(),
                "slice-v1".to_owned(),
                "expedition-v1".to_owned(),
                "dungeon-v1".to_owned(),
            ),
            grid.clone(),
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
            grid,
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
        )
        .expect("valid bounded world");
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");
        session.phase = ExpeditionSessionPhase::ExploringDungeonFloorOne;
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(3, 3)).expect("player position"));

        let cases = [
            (
                "behavior.test.telegraph_then_commit",
                ActorBehaviorRole::TelegraphThenCommit,
            ),
            (
                "behavior.test.bait_and_counter",
                ActorBehaviorRole::BaitAndCounter,
            ),
            ("behavior.test.chase_fallback", ActorBehaviorRole::Chase),
        ];

        for (behavior_ref, expected_role) in cases {
            session
                .floor_one_actors
                .spawn(GeneratedExpeditionActorState {
                    placement_index: 1,
                    tile: TileCoord::new(3, 3),
                    health: Health::new(3).expect("test actor health is non-zero"),
                    enemy_family_ref: "family.test".to_owned(),
                    enemy_archetype_id: "enemy.test".to_owned(),
                    role: "frontline".to_owned(),
                    behavior_refs: vec![behavior_ref.to_owned()],
                    presentation_requirement_ids: vec!["presentation.test".to_owned()],
                    ai_tick: 0,
                    last_movement_tick: 0,
                    stun_ticks_remaining: 0,
                    attack_telegraph_ticks: 0,
                    facing: Facing::Down,
                })
                .expect("test actor id allocates");

            session
                .advance(ActionState::default())
                .expect("contact tick");
            let actor = session.snapshot().active_floor_actors()[0];
            assert_eq!(
                actor.behavior_role(),
                expected_role,
                "behavior ref {behavior_ref} should parse to {expected_role:?}"
            );
            assert_eq!(
                actor.attack_telegraph_ticks(),
                actor.behavior_role().melee_telegraph_ticks(),
                "telegraph should match the behavior role's wind-up"
            );

            // Clean up for the next case.
            let actor_id = session.floor_one_actors.iter().next().unwrap().id();
            session.floor_one_actors.despawn(actor_id);
            session.player_health =
                Health::new(GENERATED_PLAYER_MAXIMUM_HEALTH).expect("player health is non-zero");
            session.player_health.advance_tick();
        }
    }

    #[test]
    fn behavior_role_melee_damage_and_reach_vary_by_role() {
        assert_eq!(ActorBehaviorRole::Chase.melee_damage(), 1);
        assert_eq!(ActorBehaviorRole::TelegraphThenCommit.melee_damage(), 2);
        assert_eq!(ActorBehaviorRole::BaitAndCounter.melee_damage(), 1);

        assert_eq!(ActorBehaviorRole::Chase.melee_reach_tiles(), 2);
        assert_eq!(ActorBehaviorRole::RouteDenial.melee_reach_tiles(), 2);
        assert_eq!(ActorBehaviorRole::BaitAndCounter.melee_reach_tiles(), 1);
        assert_eq!(ActorBehaviorRole::RetreatAndReset.melee_reach_tiles(), 1);
    }

    #[test]
    fn player_melee_knockback_pushes_actor_away() {
        let mut session = floor_one_session_with_actor(3);

        // Walk to just left of the actor.
        for _ in 0..8 {
            session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("approach succeeds");
        }

        let starting_actor_tile = session.snapshot().active_floor_actors()[0].tile();
        assert_eq!(starting_actor_tile, TileCoord::new(4, 3));

        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("attack succeeds");

        let actor = session.snapshot().active_floor_actors()[0];
        assert_eq!(
            actor.tile(),
            TileCoord::new(5, 3),
            "actor should be knocked back one tile"
        );
        assert_eq!(
            actor.health().current(),
            2,
            "first hit should deal 1 damage"
        );
        assert!(actor.stun_ticks_remaining() > 0, "actor should be stunned");
        assert_eq!(
            actor.attack_telegraph_ticks(),
            0,
            "pending telegraph should be canceled"
        );
    }

    #[test]
    fn player_melee_combo_deals_bonus_damage_and_pushes_two_tiles() {
        let mut session = floor_one_session_with_actor(4);
        let actor_id = session.floor_one_actors.iter().next().unwrap().id();

        // Place the actor at (2,3) so a two-tile push along the floor row has
        // room to resolve inside the box grid.
        session
            .floor_one_actors
            .get_mut(actor_id)
            .expect("actor exists")
            .tile = TileCoord::new(2, 3);
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(1, 3)).expect("player position"));
        session.player.set_facing(Facing::Right);

        // First hit: 1 damage, 1 tile knockback, starts the combo window.
        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("first strike");
        let actor = session.snapshot().active_floor_actors()[0];
        assert_eq!(
            actor.health().current(),
            3,
            "first hit should deal 1 damage"
        );
        assert_eq!(
            actor.tile(),
            TileCoord::new(3, 3),
            "first hit pushes 1 tile"
        );
        assert_eq!(
            session.player_attack.combo_count(),
            1,
            "combo window should open"
        );

        // Wait out the cooldown. The combo window stays open.
        for _ in 0..MELEE_COOLDOWN_TICKS.into() {
            session
                .advance(ActionState::default())
                .expect("cooldown tick");
        }

        // Step into range for the second strike.
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(2, 3)).expect("player position"));
        session.player.set_facing(Facing::Right);

        // Second hit inside the combo window: 2 damage and a 2-tile push.
        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("second strike");
        let actor = session.snapshot().active_floor_actors()[0];
        assert_eq!(actor.health().current(), 1, "combo should deal 2 damage");
        assert_eq!(
            actor.tile(),
            TileCoord::new(5, 3),
            "combo should push 2 tiles"
        );
        assert_eq!(
            session.player_attack.combo_count(),
            0,
            "combo should be spent"
        );
    }

    #[test]
    fn enemy_telegraph_commit_damages_other_enemies_on_swing_line() {
        let mut session = floor_one_session_with_actor(4);
        let player = TileCoord::new(4, 3);
        let elite_id = session.floor_one_actors.iter().next().unwrap().id();

        // Place an elite with two-tile reach at (2,3) and a weak ally between it
        // and the player.
        let elite = session
            .floor_one_actors
            .get_mut(elite_id)
            .expect("elite exists");
        elite.tile = TileCoord::new(2, 3);
        elite.behavior_refs = vec!["behavior.test.telegraph_then_commit".to_owned()];
        elite.attack_telegraph_ticks = 1;

        let ally_id = session
            .floor_one_actors
            .spawn(GeneratedExpeditionActorState {
                placement_index: 2,
                tile: TileCoord::new(3, 3),
                health: Health::new(1).expect("ally health is non-zero"),
                enemy_family_ref: "family.test".to_owned(),
                enemy_archetype_id: "enemy.test".to_owned(),
                role: "frontline".to_owned(),
                behavior_refs: vec!["behavior.test".to_owned()],
                presentation_requirement_ids: vec!["presentation.test".to_owned()],
                ai_tick: 0,
                last_movement_tick: 0,
                stun_ticks_remaining: 0,
                attack_telegraph_ticks: 0,
                facing: Facing::Right,
            })
            .expect("ally spawns");

        session
            .player
            .set_position(WorldPos::from_tile(player).expect("player position"));

        // Tick once so the telegraph commits. The swing line is (3,3) then (4,3).
        session
            .advance(ActionState::default())
            .expect("commit tick");

        let snapshot = session.snapshot();
        assert!(
            snapshot
                .active_floor_actors()
                .iter()
                .all(|a| a.id() != ally_id),
            "ally on the swing line should be killed by friendly fire"
        );
        assert_eq!(
            snapshot.player_health().current(),
            2,
            "player should take the elite's 2 damage through the ally"
        );
    }

    #[test]
    fn last_stand_opens_on_fatal_blow_and_survives_if_attacker_dies() {
        let mut session = floor_one_session_with_actor(1);
        let actor_id = session.floor_one_actors.iter().next().unwrap().id();

        // Player at 1 HP, actor adjacent and ready to commit a fatal hit.
        session.player_health = Health::new(1).expect("player health is non-zero");
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(3, 3)).expect("player position"));
        let actor = session
            .floor_one_actors
            .get_mut(actor_id)
            .expect("actor exists");
        actor.tile = TileCoord::new(4, 3);
        actor.attack_telegraph_ticks = 1;
        actor.facing = Facing::Left;

        session
            .advance(ActionState::default())
            .expect("fatal blow opens last stand");

        let snapshot = session.snapshot();
        assert_eq!(snapshot.phase(), ExpeditionSessionPhase::LastStand);
        assert_eq!(snapshot.player_health().current(), 1);
        assert_eq!(snapshot.last_stand_attacker(), Some(actor_id));
        assert!(snapshot.last_stand_ticks_remaining() > 0);

        // The attacker is stunned after its commit; strike back immediately and
        // kill it to earn survival.
        session.player.set_facing(Facing::Right);
        session
            .advance(ActionState::from_pressed([SemanticAction::Attack]))
            .expect("revenge strike");

        let snapshot = session.snapshot();
        assert_eq!(
            snapshot.phase(),
            ExpeditionSessionPhase::ExploringDungeonFloorOne
        );
        assert!(
            !snapshot
                .active_floor_actors()
                .iter()
                .any(|a| a.id() == actor_id)
        );
        assert_eq!(
            snapshot.player_health().current(),
            1,
            "player survives at 1 HP"
        );
        assert_eq!(snapshot.last_stand_attacker(), None);
    }

    #[test]
    fn last_stand_times_out_to_player_defeated() {
        let mut session = floor_one_session_with_actor(1);
        let actor_id = session.floor_one_actors.iter().next().unwrap().id();

        session.player_health = Health::new(1).expect("player health is non-zero");
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(3, 3)).expect("player position"));
        let actor = session
            .floor_one_actors
            .get_mut(actor_id)
            .expect("actor exists");
        actor.tile = TileCoord::new(4, 3);
        actor.attack_telegraph_ticks = 1;
        actor.facing = Facing::Left;

        session
            .advance(ActionState::default())
            .expect("fatal blow opens last stand");
        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::LastStand
        );

        // Run the window out without killing the attacker.
        for _ in 0..LAST_STAND_WINDOW_TICKS {
            session
                .advance(ActionState::default())
                .expect("last stand tick");
        }

        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::PlayerDefeated
        );
        assert!(!session.snapshot().player_health().is_alive());
    }

    #[test]
    fn telegraph_then_commit_deals_extra_damage_at_two_tile_reach() {
        let mut session = floor_one_session_with_actor(3);
        let actor_id = session.floor_one_actors.iter().next().unwrap().id();

        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(3, 3)).expect("player position"));

        let actor = session
            .floor_one_actors
            .get_mut(actor_id)
            .expect("actor exists");
        actor.tile = TileCoord::new(5, 3);
        actor.behavior_refs = vec!["behavior.test.telegraph_then_commit".to_owned()];

        // Wait for the first AI update at tick 20 (21st frame) to start the
        // telegraph.
        for _ in 0..21 {
            session
                .advance(ActionState::default())
                .expect("pre-telegraph tick");
        }
        assert!(
            session.snapshot().active_floor_actors()[0].attack_telegraph_ticks() > 0,
            "actor should begin telegraphing within two-tile reach"
        );

        // The 20-tick wind-up lands on the next 20 ticks.
        for _ in 0..20 {
            session
                .advance(ActionState::default())
                .expect("telegraph tick");
        }
        assert_eq!(
            session.snapshot().player_health().current(),
            2,
            "TelegraphThenCommit should deal 2 damage"
        );
    }

    #[test]
    fn bait_and_counter_hits_adjacent_player_quickly() {
        let mut session = floor_one_session_with_actor(3);
        let actor_id = session.floor_one_actors.iter().next().unwrap().id();

        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(3, 3)).expect("player position"));

        let actor = session
            .floor_one_actors
            .get_mut(actor_id)
            .expect("actor exists");
        actor.tile = TileCoord::new(4, 3);
        actor.behavior_refs = vec!["behavior.test.bait_and_counter".to_owned()];

        // The first AI update at tick 20 (21st frame) starts the 5-tick
        // telegraph.
        for _ in 0..21 {
            session
                .advance(ActionState::default())
                .expect("pre-telegraph tick");
        }
        assert!(
            session.snapshot().active_floor_actors()[0].attack_telegraph_ticks() > 0,
            "BaitAndCounter should telegraph at one-tile reach"
        );

        // The 5-tick wind-up lands on the next 5 ticks.
        for _ in 0..5 {
            session
                .advance(ActionState::default())
                .expect("telegraph tick");
        }
        assert_eq!(
            session.snapshot().player_health().current(),
            3,
            "BaitAndCounter should deal 1 damage with a fast wind-up"
        );
    }

    #[test]
    fn authored_behavior_roles_are_parsed_from_real_valdoth_behavior_refs() {
        // Pass 06 authored behavior ids end with a role pressure suffix.
        assert_eq!(
            ActorBehaviorRole::from_behavior_ref(
                "enemy.behavior.d01.p06_001_heat_cycling_that_changes_passability_telegraph_then_commit",
            ),
            ActorBehaviorRole::TelegraphThenCommit,
        );
        assert_eq!(
            ActorBehaviorRole::from_behavior_ref(
                "enemy.behavior.d01.p06_002_quench_channels_that_harden_or_shatter_surfaces_route_denial",
            ),
            ActorBehaviorRole::RouteDenial,
        );
        assert_eq!(
            ActorBehaviorRole::from_behavior_ref(
                "enemy.behavior.d01.p06_003_moving_slag_rivers_retreat_and_reset",
            ),
            ActorBehaviorRole::RetreatAndReset,
        );
        assert_eq!(
            ActorBehaviorRole::from_behavior_ref("behavior.test.unknown_suffix"),
            ActorBehaviorRole::Chase,
        );
    }

    #[test]
    fn combat_slice_starts_player_in_dungeon_at_entrance() {
        let mut session = floor_one_session_with_actor(3);
        // Reset the helper back to the overworld so the test proves the combat
        // slice entry point performs the transition.
        session.phase = ExpeditionSessionPhase::ExploringOverworld;
        session.player.set_position(
            player_position_for_tile(session.world.area(ExpeditionArea::OverworldRoute).arrival())
                .expect("overworld arrival position"),
        );

        session.start_combat_slice().expect("combat slice starts");

        let snapshot = session.snapshot();
        assert_eq!(
            snapshot.phase(),
            ExpeditionSessionPhase::ExploringDungeonFloorOne,
            "combat slice should begin on Floor 1"
        );
        assert_eq!(
            snapshot.player_tile(),
            Some(session.current_layout().arrival()),
            "player should stand on the dungeon arrival tile"
        );
    }

    #[test]
    fn generated_floor_one_actor_contact_can_defeat_and_freeze_the_player() {
        let mut session = floor_one_session_with_actor(3);
        let mut defeated = false;
        // Fatal damage now opens a LastStand window before defeat, so give the
        // session enough ticks for the window to time out.
        for _ in 0..300 {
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

    #[test]
    fn combat_slice_restarts_after_player_defeat() {
        let mut session = floor_one_session_with_actor(3);
        let initial_tick = session.tick();

        // Defeat the player by walking into the actor repeatedly. Fatal damage
        // opens a LastStand window, so allow time for it to time out.
        for _ in 0..300 {
            let outcome = session
                .advance(ActionState::from_held([SemanticAction::MoveRight]))
                .expect("contact tick succeeds");
            if outcome.player_defeated() {
                break;
            }
        }

        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::PlayerDefeated
        );

        session.restart_combat_slice().expect("restart succeeds");

        let snapshot = session.snapshot();
        assert_eq!(
            snapshot.phase(),
            ExpeditionSessionPhase::ExploringDungeonFloorOne,
            "restarted session should be back on Floor 1"
        );
        assert_eq!(
            snapshot.player_tile(),
            Some(session.current_layout().arrival()),
            "player should be at the dungeon arrival tile"
        );
        assert!(snapshot.player_health().is_alive());
        assert_eq!(
            snapshot.player_health().current(),
            GENERATED_PLAYER_MAXIMUM_HEALTH
        );
        assert_eq!(
            session.tick(),
            initial_tick,
            "tick should reset to starting tick"
        );
        // The test world has no authored population, so the fresh session has no
        // actors. A real generated world will respawn from its Floor 1 population.
        assert!(session.snapshot().active_floor_actors().is_empty());
    }

    #[test]
    fn completed_expedition_can_restart_from_overworld() {
        let mut session = floor_one_session_with_actor(1);
        session.phase = ExpeditionSessionPhase::FloorOneComplete;
        session
            .player
            .set_position(WorldPos::from_tile(TileCoord::new(5, 3)).expect("descent position"));
        session
            .advance(ActionState::default())
            .expect("frozen tick");

        session.restart_expedition().expect("restart succeeds");

        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::ExploringOverworld
        );
        assert_eq!(session.tick(), 0);
        assert_eq!(
            session.snapshot().player_tile(),
            Some(TileCoord::new(2, 3)),
            "new run should start at the overworld arrival"
        );
        assert_eq!(
            session.snapshot().player_health().current(),
            GENERATED_PLAYER_MAXIMUM_HEALTH
        );
    }

    #[test]
    fn consumable_reward_can_restore_health_once() {
        let mut session = floor_one_session_with_actor(1);
        session.inventory = ExpeditionInventory::from_parts(
            Some("item.test.consumable".to_owned()),
            Some("consumable".to_owned()),
            Some("rarity.common".to_owned()),
        )
        .expect("valid test reward");
        session.player_health.set_current(1);

        let outcome = session
            .advance(ActionState::from_pressed([SemanticAction::UseItem]))
            .expect("use-item tick succeeds");

        assert!(outcome.used_inventory_item());
        assert_eq!(
            session.snapshot().player_health().current(),
            GENERATED_PLAYER_MAXIMUM_HEALTH
        );
        assert!(session.snapshot().inventory().is_empty());
    }

    #[test]
    fn non_consumable_reward_stays_carried_when_use_item_is_pressed() {
        let mut session = floor_one_session_with_actor(1);
        session.inventory = ExpeditionInventory::from_parts(
            Some("item.test.weapon".to_owned()),
            Some("weapon".to_owned()),
            Some("rarity.common".to_owned()),
        )
        .expect("valid test reward");
        session.player_health.set_current(1);

        let outcome = session
            .advance(ActionState::from_pressed([SemanticAction::UseItem]))
            .expect("use-item tick succeeds");

        assert!(!outcome.used_inventory_item());
        assert_eq!(session.snapshot().player_health().current(), 1);
        assert_eq!(
            session.snapshot().inventory().item_definition_id(),
            Some("item.test.weapon")
        );
    }

    pub(crate) fn floor_one_session_with_actor(actor_health: u8) -> GeneratedExpeditionSession {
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
            TileCoord::new(2, 3),
            TileCoord::new(5, 3),
            grid,
            TileCoord::new(2, 3),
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
                ai_tick: 0,
                last_movement_tick: 0,
                stun_ticks_remaining: 0,
                attack_telegraph_ticks: 0,
                facing: Facing::Down,
            })
            .expect("test actor id allocates");
        session
    }

    pub(crate) fn boxed_floor_grid() -> TileGrid {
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

#[cfg(test)]
pub(crate) use tests::boxed_floor_grid;

fn player_position_for_tile(tile: TileCoord) -> Result<WorldPos, ExpeditionSessionError> {
    WorldPos::from_tile(tile).ok_or(ExpeditionSessionError::CoordinateOverflow)
}

fn actor_body_for_tile(tile: TileCoord) -> Result<AxisAlignedBox, ExpeditionSessionError> {
    let tile_origin =
        WorldPos::from_tile(tile).ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    let body_origin = tile_origin
        .checked_offset(WorldDelta::from_units(
            GENERATED_ACTOR_BODY_OFFSET_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
            GENERATED_ACTOR_BODY_OFFSET_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
        ))
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    AxisAlignedBox::new(
        body_origin,
        GENERATED_ACTOR_BODY_SIZE_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
        GENERATED_ACTOR_BODY_SIZE_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
    )
    .ok_or(ExpeditionSessionError::CoordinateOverflow)
}

/// Axis-aligned region covering one discrete actor body step from `from` to
/// `to`. Both inputs share the same size, so this is the union bounding box.
fn swept_body(
    from: AxisAlignedBox,
    to: AxisAlignedBox,
) -> Result<AxisAlignedBox, ExpeditionSessionError> {
    let origin_x = from.origin().x_units().min(to.origin().x_units());
    let origin_y = from.origin().y_units().min(to.origin().y_units());
    let end_x = from
        .origin()
        .x_units()
        .checked_add(from.width_units())
        .and_then(|from_end| {
            to.origin()
                .x_units()
                .checked_add(to.width_units())
                .map(|to_end| from_end.max(to_end))
        })
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    let end_y = from
        .origin()
        .y_units()
        .checked_add(from.height_units())
        .and_then(|from_end| {
            to.origin()
                .y_units()
                .checked_add(to.height_units())
                .map(|to_end| from_end.max(to_end))
        })
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    AxisAlignedBox::new(
        WorldPos::from_units(origin_x, origin_y),
        end_x - origin_x,
        end_y - origin_y,
    )
    .ok_or(ExpeditionSessionError::CoordinateOverflow)
}

fn actor_contact_box_for_tile(tile: TileCoord) -> Result<AxisAlignedBox, ExpeditionSessionError> {
    let body = actor_body_for_tile(tile)?;
    let contact_origin = body
        .origin()
        .checked_offset(WorldDelta::from_units(
            -GENERATED_ACTOR_CONTACT_PADDING_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
            -GENERATED_ACTOR_CONTACT_PADDING_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
        ))
        .ok_or(ExpeditionSessionError::CoordinateOverflow)?;
    let contact_size = (GENERATED_ACTOR_BODY_SIZE_PIXELS
        + 2 * GENERATED_ACTOR_CONTACT_PADDING_PIXELS)
        * WORLD_UNITS_PER_LOGICAL_PIXEL;
    AxisAlignedBox::new(contact_origin, contact_size, contact_size)
        .ok_or(ExpeditionSessionError::CoordinateOverflow)
}
