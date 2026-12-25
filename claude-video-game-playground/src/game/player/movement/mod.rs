//! Deterministic player movement intent and collision footprint.

use crate::{
    game::collision::narrowphase::AxisAlignedBox,
    input::{ActionState, SemanticAction},
    world::coordinates::{TileCoord, WORLD_UNITS_PER_LOGICAL_PIXEL, WorldDelta, WorldPos},
};

pub const PLAYER_SPRITE_WIDTH_PIXELS: u32 = 12;
pub const PLAYER_SPRITE_HEIGHT_PIXELS: u32 = 14;
const PLAYER_HITBOX_OFFSET_X_PIXELS: i64 = 2;
const PLAYER_HITBOX_OFFSET_Y_PIXELS: i64 = 6;
const PLAYER_HITBOX_WIDTH_PIXELS: i64 = 8;
const PLAYER_HITBOX_HEIGHT_PIXELS: i64 = 8;
const CARDINAL_SPEED_UNITS_PER_TICK: i64 = 2 * WORLD_UNITS_PER_LOGICAL_PIXEL;
// `362 * sqrt(2)` is just under a two-pixel cardinal step, avoiding a faster
// diagonal while preserving integer-only, repeatable simulation.
const DIAGONAL_SPEED_UNITS_PER_TICK: i64 = 362;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Facing {
    Up,
    Down,
    Left,
    Right,
}

/// The read-only player projection available to presentation and future save
/// DTO owners. It contains no renderer or platform type.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct PlayerSnapshot {
    position: WorldPos,
    facing: Facing,
}

impl PlayerSnapshot {
    #[must_use]
    pub const fn position(self) -> WorldPos {
        self.position
    }

    #[must_use]
    pub const fn facing(self) -> Facing {
        self.facing
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct PlayerState {
    position: WorldPos,
    facing: Facing,
}

impl PlayerState {
    #[must_use]
    pub(crate) fn new(position: WorldPos) -> Self {
        Self {
            position,
            facing: Facing::Down,
        }
    }

    /// Reconstitutes a saved player body state.
    #[must_use]
    pub(crate) const fn from_parts(position: WorldPos, facing: Facing) -> Self {
        Self { position, facing }
    }

    #[must_use]
    pub(crate) const fn position(self) -> WorldPos {
        self.position
    }

    #[must_use]
    pub(crate) const fn facing(self) -> Facing {
        self.facing
    }

    pub(crate) fn set_position(&mut self, position: WorldPos) {
        self.position = position;
    }

    pub(crate) fn set_facing(&mut self, facing: Facing) {
        self.facing = facing;
    }

    #[must_use]
    pub(crate) fn collision_box_at(position: WorldPos) -> Option<AxisAlignedBox> {
        let origin = position.checked_offset(WorldDelta::from_units(
            PLAYER_HITBOX_OFFSET_X_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
            PLAYER_HITBOX_OFFSET_Y_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
        ))?;
        AxisAlignedBox::new(
            origin,
            PLAYER_HITBOX_WIDTH_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
            PLAYER_HITBOX_HEIGHT_PIXELS * WORLD_UNITS_PER_LOGICAL_PIXEL,
        )
    }

    /// Returns the tile containing the center of the player's collision
    /// footprint. Interaction/session routing should use this rather than the
    /// visual sprite's top-left tile, because the sprite deliberately has a
    /// foot-box offset.
    #[must_use]
    pub(crate) fn collision_anchor_tile_at(position: WorldPos) -> Option<TileCoord> {
        let bounds = Self::collision_box_at(position)?;
        WorldPos::from_units(
            bounds
                .origin()
                .x_units()
                .checked_add(bounds.width_units() / 2)?,
            bounds
                .origin()
                .y_units()
                .checked_add(bounds.height_units() / 2)?,
        )
        .tile_floor()
    }

    #[must_use]
    pub(crate) const fn snapshot(self) -> PlayerSnapshot {
        PlayerSnapshot {
            position: self.position,
            facing: self.facing,
        }
    }
}

/// A single tick's movement request derived strictly from semantic held state.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct MovementIntent {
    delta: WorldDelta,
    facing: Option<Facing>,
}

impl MovementIntent {
    #[must_use]
    pub(crate) const fn delta(self) -> WorldDelta {
        self.delta
    }

    #[must_use]
    pub(crate) const fn facing(self) -> Option<Facing> {
        self.facing
    }
}

#[must_use]
pub(crate) fn movement_intent(actions: ActionState) -> MovementIntent {
    let horizontal = signed_axis(
        actions.is_held(SemanticAction::MoveLeft),
        actions.is_held(SemanticAction::MoveRight),
    );
    let vertical = signed_axis(
        actions.is_held(SemanticAction::MoveUp),
        actions.is_held(SemanticAction::MoveDown),
    );
    let speed = if horizontal != 0 && vertical != 0 {
        DIAGONAL_SPEED_UNITS_PER_TICK
    } else {
        CARDINAL_SPEED_UNITS_PER_TICK
    };
    let facing = if vertical < 0 {
        Some(Facing::Up)
    } else if vertical > 0 {
        Some(Facing::Down)
    } else if horizontal < 0 {
        Some(Facing::Left)
    } else if horizontal > 0 {
        Some(Facing::Right)
    } else {
        None
    };

    MovementIntent {
        delta: WorldDelta::from_units(i64::from(horizontal) * speed, i64::from(vertical) * speed),
        facing,
    }
}

fn signed_axis(negative_held: bool, positive_held: bool) -> i8 {
    match (negative_held, positive_held) {
        (true, false) => -1,
        (false, true) => 1,
        (false, false) | (true, true) => 0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn opposing_actions_cancel_and_diagonal_is_not_faster() {
        let cancelled = movement_intent(ActionState::from_held([
            SemanticAction::MoveLeft,
            SemanticAction::MoveRight,
        ]));
        assert_eq!(cancelled.delta(), WorldDelta::default());

        let diagonal = movement_intent(ActionState::from_held([
            SemanticAction::MoveRight,
            SemanticAction::MoveDown,
        ]));
        assert_eq!(diagonal.delta(), WorldDelta::from_units(362, 362));
        assert_eq!(diagonal.facing(), Some(Facing::Down));
    }
}
