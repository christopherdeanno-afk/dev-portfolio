//! First deterministic player melee ability.

use crate::{
    game::{
        collision::{hitboxes::Hitbox, narrowphase::AxisAlignedBox},
        player::movement::{Facing, PLAYER_SPRITE_HEIGHT_PIXELS, PLAYER_SPRITE_WIDTH_PIXELS},
    },
    input::{ActionState, SemanticAction},
    world::coordinates::{WORLD_UNITS_PER_LOGICAL_PIXEL, WorldDelta, WorldPos},
};

pub const MELEE_DAMAGE: u8 = 1;
const MELEE_COOLDOWN_TICKS: u8 = 12;
const MELEE_FLASH_TICKS: u8 = 4;
const MELEE_REACH_PIXELS: i64 = 10;
const MELEE_THICKNESS_PIXELS: i64 = 8;

/// The one-tick damage event produced by a successful primary attack start.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct MeleeStrike {
    hitbox: Hitbox,
}

impl MeleeStrike {
    #[must_use]
    pub(crate) const fn hitbox(self) -> Hitbox {
        self.hitbox
    }
}

/// Tracks ability cooldown and a short visual-active window independently from
/// held movement actions. Attacks require a new semantic press edge.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub(crate) struct MeleeAttackState {
    cooldown_ticks: u8,
    flash_ticks: u8,
}

impl MeleeAttackState {
    pub(crate) fn advance_tick(&mut self) {
        self.cooldown_ticks = self.cooldown_ticks.saturating_sub(1);
        self.flash_ticks = self.flash_ticks.saturating_sub(1);
    }

    #[must_use]
    pub(crate) fn try_start(
        &mut self,
        actions: ActionState,
        position: WorldPos,
        facing: Facing,
    ) -> Option<MeleeStrike> {
        if !actions.was_pressed(SemanticAction::Attack) || self.cooldown_ticks != 0 {
            return None;
        }
        let hitbox = melee_hitbox(position, facing)?;
        self.cooldown_ticks = MELEE_COOLDOWN_TICKS;
        self.flash_ticks = MELEE_FLASH_TICKS;
        Some(MeleeStrike {
            hitbox: Hitbox::new(hitbox),
        })
    }

    #[must_use]
    pub(crate) const fn is_visually_active(self) -> bool {
        self.flash_ticks != 0
    }
}

fn melee_hitbox(position: WorldPos, facing: Facing) -> Option<AxisAlignedBox> {
    let width = i64::from(PLAYER_SPRITE_WIDTH_PIXELS);
    let height = i64::from(PLAYER_SPRITE_HEIGHT_PIXELS);
    let (offset_x, offset_y, hitbox_width, hitbox_height) = match facing {
        Facing::Up => (
            2,
            -MELEE_REACH_PIXELS,
            MELEE_THICKNESS_PIXELS,
            MELEE_REACH_PIXELS,
        ),
        Facing::Down => (2, height, MELEE_THICKNESS_PIXELS, MELEE_REACH_PIXELS),
        Facing::Left => (
            -MELEE_REACH_PIXELS,
            3,
            MELEE_REACH_PIXELS,
            MELEE_THICKNESS_PIXELS,
        ),
        Facing::Right => (width, 3, MELEE_REACH_PIXELS, MELEE_THICKNESS_PIXELS),
    };
    let origin = position.checked_offset(WorldDelta::from_units(
        offset_x * WORLD_UNITS_PER_LOGICAL_PIXEL,
        offset_y * WORLD_UNITS_PER_LOGICAL_PIXEL,
    ))?;
    AxisAlignedBox::new(
        origin,
        hitbox_width * WORLD_UNITS_PER_LOGICAL_PIXEL,
        hitbox_height * WORLD_UNITS_PER_LOGICAL_PIXEL,
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn attack_requires_a_press_edge_and_respects_its_cooldown() {
        let position = WorldPos::from_logical_pixels(32, 32).unwrap();
        let mut attack = MeleeAttackState::default();
        let pressed = ActionState::from_pressed([SemanticAction::Attack]);

        assert!(attack.try_start(pressed, position, Facing::Right).is_some());
        assert!(attack.is_visually_active());
        assert_eq!(attack.cooldown_ticks, MELEE_COOLDOWN_TICKS);
        assert!(attack.try_start(pressed, position, Facing::Right).is_none());
        for _ in 0..MELEE_COOLDOWN_TICKS {
            attack.advance_tick();
        }
        assert!(attack.try_start(pressed, position, Facing::Right).is_some());
    }
}
