//! The first deterministic local gameplay composition.
//!
//! This deliberately small state is a real player/world/collision loop, not a
//! generated save, combat system, or content runtime. Rendering consumes only
//! its snapshots; platform code does not own it.

pub mod collision;
pub mod entities;
pub mod expedition_session;
pub mod expedition_session_save;
pub mod inventory;
pub mod player;

use std::fmt;

use crate::{
    game::{
        collision::{
            hurtboxes::Hurtbox, narrowphase::AxisAlignedBox, tile_grid::collides_with_solid_tiles,
        },
        entities::{
            core::LocalEntityId,
            lifecycle::{LocalEntityLifecycleError, LocalEntityRoster},
        },
        player::{
            abilities::{MELEE_DAMAGE, MeleeAttackState, MeleeStrike},
            health::{Health, HealthSnapshot},
            movement::{PlayerSnapshot, PlayerState, movement_intent},
        },
    },
    input::{ActionState, SemanticAction},
    world::{
        coordinates::{TileCoord, WorldDelta, WorldPos},
        tiles::{TileGrid, TileKind},
    },
};

const LOCAL_WORLD_WIDTH_TILES: i32 = 24;
const LOCAL_WORLD_HEIGHT_TILES: i32 = 16;
const PLAYER_MAXIMUM_HEALTH: u8 = 4;
const ENEMY_MAXIMUM_HEALTH: u8 = 3;
const PLAYER_CONTACT_IMMUNITY_TICKS: u16 = 30;
pub const LOCAL_ENEMY_SPRITE_WIDTH_PIXELS: u32 = 10;
pub const LOCAL_ENEMY_SPRITE_HEIGHT_PIXELS: u32 = 12;
const ENEMY_HURTBOX_OFFSET_X_PIXELS: i64 = 1;
const ENEMY_HURTBOX_OFFSET_Y_PIXELS: i64 = 2;
const ENEMY_HURTBOX_WIDTH_PIXELS: i64 = 8;
const ENEMY_HURTBOX_HEIGHT_PIXELS: i64 = 9;
const ENEMY_CONTACT_PADDING_PIXELS: i64 = 2;

/// A read-only tile-grid projection. It is a temporary code-owned test world,
/// not generated content and not a content-bundle format.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct LocalWorldSnapshot {
    tiles: TileGrid,
}

impl LocalWorldSnapshot {
    #[must_use]
    pub const fn width_tiles(&self) -> i32 {
        self.tiles.width_tiles()
    }

    #[must_use]
    pub const fn height_tiles(&self) -> i32 {
        self.tiles.height_tiles()
    }

    /// Returns the semantic tile role, if this coordinate lies in the fixture.
    #[must_use]
    pub fn tile_kind(&self, tile: TileCoord) -> Option<TileKind> {
        self.tiles.tile_kind(tile)
    }

    /// Out-of-bounds positions are solid for this local collision fixture.
    #[must_use]
    pub fn is_solid(&self, tile: TileCoord) -> bool {
        self.tile_kind(tile).is_none_or(TileKind::is_solid)
    }
}

#[derive(Clone, Debug, Eq, PartialEq)]
struct LocalTestWorld {
    snapshot: LocalWorldSnapshot,
}

impl LocalTestWorld {
    fn new() -> Self {
        let mut tiles = TileGrid::filled(
            LOCAL_WORLD_WIDTH_TILES,
            LOCAL_WORLD_HEIGHT_TILES,
            TileKind::Floor,
        )
        .expect("small local-world dimensions fit the tile grid");
        let mut set_wall = |x: i32, y: i32| {
            let replaced = tiles.set_tile_kind(TileCoord::new(x, y), TileKind::Wall);
            debug_assert!(replaced);
        };

        for x in 0..LOCAL_WORLD_WIDTH_TILES {
            set_wall(x, 0);
            set_wall(x, LOCAL_WORLD_HEIGHT_TILES - 1);
        }
        for y in 0..LOCAL_WORLD_HEIGHT_TILES {
            set_wall(0, y);
            set_wall(LOCAL_WORLD_WIDTH_TILES - 1, y);
        }
        // A small fixed layout exercises blocking and axis-separated wall
        // sliding without standing in for procedural authored content.
        for y in 3..13 {
            set_wall(11, y);
        }
        for x in 4..9 {
            set_wall(x, 8);
        }

        Self {
            snapshot: LocalWorldSnapshot { tiles },
        }
    }

    fn collides(&self, bounds: AxisAlignedBox) -> bool {
        collides_with_solid_tiles(&self.snapshot.tiles, bounds)
    }

    fn snapshot(&self) -> LocalWorldSnapshot {
        self.snapshot.clone()
    }
}

/// A read-only code-owned enemy fixture. It deliberately has no authored
/// identity, AI behavior tree, loot, or content record.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct LocalEnemySnapshot {
    id: LocalEntityId,
    position: WorldPos,
    health: HealthSnapshot,
}

/// The bounded local session phase exposed to presentation. `Defeated` is a
/// local-fixture condition only; it does not define checkpoint, narrative,
/// persistence, or ordinary-death consequences for the finished game.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum LocalSessionPhase {
    Playing,
    Defeated,
}

impl LocalEnemySnapshot {
    /// Runtime identity for this active local actor. It is not authored content
    /// identity and is not a persistent save identity.
    #[must_use]
    pub const fn id(self) -> LocalEntityId {
        self.id
    }

    #[must_use]
    pub const fn position(self) -> WorldPos {
        self.position
    }

    #[must_use]
    pub const fn health(self) -> HealthSnapshot {
        self.health
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
struct LocalEnemyState {
    position: WorldPos,
    health: Health,
}

impl LocalEnemyState {
    fn sentry_fixture() -> Self {
        Self {
            position: WorldPos::from_logical_pixels(8 * 16, 3 * 16)
                .expect("small local-world enemy coordinates fit"),
            health: Health::new(ENEMY_MAXIMUM_HEALTH).expect("enemy maximum health is non-zero"),
        }
    }

    fn hurtbox(self) -> Option<Hurtbox> {
        let origin = self.position.checked_offset(WorldDelta::from_units(
            ENEMY_HURTBOX_OFFSET_X_PIXELS
                * crate::world::coordinates::WORLD_UNITS_PER_LOGICAL_PIXEL,
            ENEMY_HURTBOX_OFFSET_Y_PIXELS
                * crate::world::coordinates::WORLD_UNITS_PER_LOGICAL_PIXEL,
        ))?;
        Some(Hurtbox::new(AxisAlignedBox::new(
            origin,
            ENEMY_HURTBOX_WIDTH_PIXELS * crate::world::coordinates::WORLD_UNITS_PER_LOGICAL_PIXEL,
            ENEMY_HURTBOX_HEIGHT_PIXELS * crate::world::coordinates::WORLD_UNITS_PER_LOGICAL_PIXEL,
        )?))
    }

    fn body(self) -> Option<AxisAlignedBox> {
        Some(self.hurtbox()?.bounds())
    }

    fn contact_box(self) -> Option<AxisAlignedBox> {
        let padding_units =
            ENEMY_CONTACT_PADDING_PIXELS * crate::world::coordinates::WORLD_UNITS_PER_LOGICAL_PIXEL;
        let body = self.body()?;
        let origin = body
            .origin()
            .checked_offset(WorldDelta::from_units(-padding_units, -padding_units))?;
        AxisAlignedBox::new(
            origin,
            body.width_units()
                .checked_add(padding_units.checked_mul(2)?)?,
            body.height_units()
                .checked_add(padding_units.checked_mul(2)?)?,
        )
    }

    const fn snapshot(self, id: LocalEntityId) -> LocalEnemySnapshot {
        LocalEnemySnapshot {
            id,
            position: self.position,
            health: self.health.snapshot(),
        }
    }
}

/// Read-only world/player state passed across the simulation-to-presentation
/// boundary. It has no SDL, renderer, save, or device identifiers.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct LocalGameSnapshot {
    tick: u64,
    phase: LocalSessionPhase,
    player: PlayerSnapshot,
    player_health: HealthSnapshot,
    player_is_attacking: bool,
    enemies: Vec<LocalEnemySnapshot>,
    world: LocalWorldSnapshot,
}

impl LocalGameSnapshot {
    #[must_use]
    pub const fn tick(&self) -> u64 {
        self.tick
    }

    #[must_use]
    pub const fn phase(&self) -> LocalSessionPhase {
        self.phase
    }

    #[must_use]
    pub const fn player(&self) -> PlayerSnapshot {
        self.player
    }

    #[must_use]
    pub const fn player_health(&self) -> HealthSnapshot {
        self.player_health
    }

    #[must_use]
    pub const fn player_is_attacking(&self) -> bool {
        self.player_is_attacking
    }

    #[must_use]
    pub fn enemies(&self) -> &[LocalEnemySnapshot] {
        &self.enemies
    }

    #[must_use]
    pub const fn world(&self) -> &LocalWorldSnapshot {
        &self.world
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum LocalGameError {
    TickOverflow,
    CoordinateOverflow,
    EntityIdOverflow,
}

impl fmt::Display for LocalGameError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::TickOverflow => write!(formatter, "local game tick counter overflowed"),
            Self::CoordinateOverflow => {
                write!(formatter, "local game coordinate calculation overflowed")
            }
            Self::EntityIdOverflow => write!(formatter, "local game entity identifier overflowed"),
        }
    }
}

impl std::error::Error for LocalGameError {}

/// Single-writer local gameplay state. Every `advance` consumes one semantic
/// action snapshot and executes exactly one deterministic simulation tick.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct LocalGameState {
    tick: u64,
    phase: LocalSessionPhase,
    player: PlayerState,
    player_health: Health,
    player_attack: MeleeAttackState,
    enemies: LocalEntityRoster<LocalEnemyState>,
    world: LocalTestWorld,
}

impl LocalGameState {
    #[must_use]
    pub fn new() -> Self {
        let mut enemies = LocalEntityRoster::new();
        enemies
            .spawn(LocalEnemyState::sentry_fixture())
            .expect("first local fixture entity identifier fits");
        Self {
            tick: 0,
            phase: LocalSessionPhase::Playing,
            player: Self::spawn_player(),
            player_health: Health::new(PLAYER_MAXIMUM_HEALTH)
                .expect("player maximum health is non-zero"),
            player_attack: MeleeAttackState::default(),
            enemies,
            world: LocalTestWorld::new(),
        }
    }

    #[must_use]
    pub const fn tick(&self) -> u64 {
        self.tick
    }

    /// Advances one local authoritative tick. Movement uses X-then-Y collision
    /// resolution; attacks require a semantic press edge and health damage uses
    /// local-tick immunity rather than host-frame timing. `Confirm` restarts a
    /// defeated local fixture on a press edge only.
    pub fn advance(&mut self, actions: ActionState) -> Result<(), LocalGameError> {
        if self.phase == LocalSessionPhase::Defeated || !self.player_health.is_alive() {
            self.phase = LocalSessionPhase::Defeated;
            if actions.was_pressed(SemanticAction::Confirm) {
                self.restart_local_fixture()?;
            }
            self.tick = self
                .tick
                .checked_add(1)
                .ok_or(LocalGameError::TickOverflow)?;
            return Ok(());
        }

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
        self.resolve_enemy_contact()?;
        if !self.player_health.is_alive() {
            self.phase = LocalSessionPhase::Defeated;
            self.player_attack = MeleeAttackState::default();
        }
        self.tick = self
            .tick
            .checked_add(1)
            .ok_or(LocalGameError::TickOverflow)?;
        Ok(())
    }

    #[must_use]
    pub fn snapshot(&self) -> LocalGameSnapshot {
        LocalGameSnapshot {
            tick: self.tick,
            phase: self.phase,
            player: self.player.snapshot(),
            player_health: self.player_health.snapshot(),
            player_is_attacking: self.player_attack.is_visually_active(),
            enemies: self
                .enemies
                .iter()
                .map(|entity| entity.payload().snapshot(entity.id()))
                .collect(),
            world: self.world.snapshot(),
        }
    }

    fn resolve_axis(&mut self, x_units: i64, y_units: i64) -> Result<(), LocalGameError> {
        if x_units == 0 && y_units == 0 {
            return Ok(());
        }
        let candidate = self
            .player
            .position()
            .checked_offset(WorldDelta::from_units(x_units, y_units))
            .ok_or(LocalGameError::CoordinateOverflow)?;
        let bounds =
            PlayerState::collision_box_at(candidate).ok_or(LocalGameError::CoordinateOverflow)?;
        let mut collides_enemy_body = false;
        for entity in self.enemies.iter() {
            let body = entity
                .payload()
                .body()
                .ok_or(LocalGameError::CoordinateOverflow)?;
            if bounds.overlaps(body) {
                collides_enemy_body = true;
                break;
            }
        }
        if !self.world.collides(bounds) && !collides_enemy_body {
            self.player.set_position(candidate);
        }
        Ok(())
    }

    fn spawn_player() -> PlayerState {
        PlayerState::new(
            WorldPos::from_logical_pixels(3 * 16, 3 * 16)
                .expect("small local-world spawn coordinates fit"),
        )
    }

    fn restart_local_fixture(&mut self) -> Result<(), LocalGameError> {
        self.phase = LocalSessionPhase::Playing;
        self.player = Self::spawn_player();
        self.player_health =
            Health::new(PLAYER_MAXIMUM_HEALTH).expect("player maximum health is non-zero");
        self.player_attack = MeleeAttackState::default();
        self.enemies.clear();
        self.spawn_sentry_fixture()
    }

    fn spawn_sentry_fixture(&mut self) -> Result<(), LocalGameError> {
        self.enemies
            .spawn(LocalEnemyState::sentry_fixture())
            .map(|_| ())
            .map_err(|error| match error {
                LocalEntityLifecycleError::IdExhausted => LocalGameError::EntityIdOverflow,
            })
    }

    fn resolve_melee_strike(&mut self, strike: MeleeStrike) -> Result<(), LocalGameError> {
        let mut hit_entity_id = None;
        for entity in self.enemies.iter() {
            let hurtbox = entity
                .payload()
                .hurtbox()
                .ok_or(LocalGameError::CoordinateOverflow)?;
            if hurtbox.is_hit_by(strike.hitbox()) {
                hit_entity_id = Some(entity.id());
                break;
            }
        }
        let Some(hit_entity_id) = hit_entity_id else {
            return Ok(());
        };
        let enemy = self
            .enemies
            .get_mut(hit_entity_id)
            .expect("active local actor remained present during one deterministic tick");
        enemy.health.receive_damage(MELEE_DAMAGE, 0);
        if !enemy.health.is_alive() {
            self.enemies.despawn(hit_entity_id);
        }
        Ok(())
    }

    fn resolve_enemy_contact(&mut self) -> Result<(), LocalGameError> {
        let player_bounds = PlayerState::collision_box_at(self.player.position())
            .ok_or(LocalGameError::CoordinateOverflow)?;
        for entity in self.enemies.iter() {
            let enemy_contact_box = entity
                .payload()
                .contact_box()
                .ok_or(LocalGameError::CoordinateOverflow)?;
            if player_bounds.overlaps(enemy_contact_box) {
                self.player_health
                    .receive_damage(1, PLAYER_CONTACT_IMMUNITY_TICKS);
                break;
            }
        }
        Ok(())
    }
}

impl Default for LocalGameState {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::input::SemanticAction;

    fn advance_for(
        game: &mut LocalGameState,
        actions: impl IntoIterator<Item = SemanticAction>,
        ticks: usize,
    ) {
        let actions = ActionState::from_held(actions);
        for _ in 0..ticks {
            game.advance(actions).unwrap();
        }
    }

    #[test]
    fn fixed_action_script_is_repeatable_and_tick_aligned() {
        let mut first = LocalGameState::new();
        let mut second = LocalGameState::new();
        for game in [&mut first, &mut second] {
            advance_for(game, [SemanticAction::MoveRight], 17);
            advance_for(
                game,
                [SemanticAction::MoveRight, SemanticAction::MoveDown],
                23,
            );
            advance_for(game, [SemanticAction::MoveDown], 11);
        }

        assert_eq!(first.snapshot(), second.snapshot());
        assert_eq!(first.tick(), 51);
    }

    #[test]
    fn solid_world_blocks_motion_but_allows_axis_separated_sliding() {
        let mut game = LocalGameState::new();
        // Move out of the sentry fixture's row so this regression continues to
        // exercise the independent static world wall.
        advance_for(&mut game, [SemanticAction::MoveDown], 16);
        advance_for(&mut game, [SemanticAction::MoveRight], 100);
        let blocked_x = game.snapshot().player().position().x_units();
        advance_for(
            &mut game,
            [SemanticAction::MoveRight, SemanticAction::MoveDown],
            10,
        );
        let after_slide = game.snapshot().player().position();

        assert_eq!(after_slide.x_units(), blocked_x);
        assert!(after_slide.y_units() > 3 * 16 * 256);
    }

    #[test]
    fn snapshots_are_read_only_projections_of_local_state() {
        let game = LocalGameState::new();
        let snapshot = game.snapshot();

        assert_eq!(snapshot.tick(), 0);
        assert_eq!(snapshot.phase(), LocalSessionPhase::Playing);
        assert!(snapshot.world().is_solid(TileCoord::new(0, 0)));
        assert!(!snapshot.world().is_solid(TileCoord::new(3, 3)));
        assert_eq!(
            snapshot.world().tile_kind(TileCoord::new(0, 0)),
            Some(TileKind::Wall)
        );
        assert_eq!(
            snapshot.world().tile_kind(TileCoord::new(3, 3)),
            Some(TileKind::Floor)
        );
        assert_eq!(snapshot.player_health().current(), PLAYER_MAXIMUM_HEALTH);
        assert_eq!(snapshot.enemies().len(), 1);
    }

    #[test]
    fn melee_press_edges_damage_and_then_defeat_the_sentry_fixture() {
        let mut game = LocalGameState::new();
        advance_for(&mut game, [SemanticAction::MoveRight], 30);

        for expected_health in [2, 1, 0] {
            game.advance(ActionState::from_pressed([SemanticAction::Attack]))
                .unwrap();
            if expected_health == 0 {
                assert!(game.snapshot().enemies().is_empty());
            } else {
                assert_eq!(
                    game.snapshot().enemies()[0].health().current(),
                    expected_health
                );
            }
            for _ in 0..12 {
                game.advance(ActionState::default()).unwrap();
            }
        }
    }

    #[test]
    fn contact_damage_is_limited_by_local_tick_immunity() {
        let mut game = LocalGameState::new();
        advance_for(&mut game, [SemanticAction::MoveRight], 36);
        let after_contact = game.snapshot().player_health();
        assert_eq!(after_contact.current(), PLAYER_MAXIMUM_HEALTH - 1);
        assert!(after_contact.invulnerability_ticks() > 0);

        for _ in 0..5 {
            game.advance(ActionState::default()).unwrap();
        }
        assert_eq!(
            game.snapshot().player_health().current(),
            after_contact.current()
        );
    }

    #[test]
    fn living_sentry_blocks_movement_but_is_attackable_from_contact_range() {
        let mut game = LocalGameState::new();
        advance_for(&mut game, [SemanticAction::MoveRight], 40);

        let player_bounds = PlayerState::collision_box_at(game.player.position()).unwrap();
        let sentry_body = game
            .enemies
            .iter()
            .next()
            .unwrap()
            .payload()
            .body()
            .unwrap();
        assert!(player_bounds.max_exclusive_x_units() <= sentry_body.origin().x_units());
        assert!(
            sentry_body.origin().x_units() - player_bounds.max_exclusive_x_units()
                < 2 * crate::world::coordinates::WORLD_UNITS_PER_LOGICAL_PIXEL
        );

        game.advance(ActionState::from_pressed([SemanticAction::Attack]))
            .unwrap();
        assert_eq!(game.snapshot().enemies()[0].health().current(), 2);
    }

    #[test]
    fn defeat_freezes_the_fixture_until_confirm_restarts_it_on_a_press_edge() {
        let mut game = LocalGameState::new();
        advance_for(&mut game, [SemanticAction::MoveRight], 36);
        for _ in 0..120 {
            game.advance(ActionState::default()).unwrap();
        }

        let defeated = game.snapshot();
        assert_eq!(defeated.phase(), LocalSessionPhase::Defeated);
        assert!(!defeated.player_health().is_alive());
        assert_eq!(defeated.enemies().len(), 1);

        game.advance(ActionState::from_held([SemanticAction::Confirm]))
            .unwrap();
        assert_eq!(game.snapshot().phase(), LocalSessionPhase::Defeated);

        let tick_before_restart = game.tick();
        game.advance(ActionState::from_pressed([SemanticAction::Confirm]))
            .unwrap();
        let restarted = game.snapshot();
        assert_eq!(restarted.phase(), LocalSessionPhase::Playing);
        assert_eq!(restarted.player_health().current(), PLAYER_MAXIMUM_HEALTH);
        assert_eq!(
            restarted.player().position(),
            LocalGameState::new().snapshot().player().position()
        );
        assert_eq!(restarted.enemies().len(), 1);
        assert_eq!(game.tick(), tick_before_restart + 1);
    }
}
