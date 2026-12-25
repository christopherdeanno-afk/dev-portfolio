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
pub(crate) const MELEE_COOLDOWN_TICKS: u8 = 12;
const MELEE_FLASH_TICKS: u8 = 4;
const MELEE_REACH_PIXELS: i64 = 16;
const MELEE_THICKNESS_PIXELS: i64 = 8;
const MELEE_COMBO_WINDOW_TICKS: u8 = 18;

/// The one-tick damage event produced by a successful primary attack start.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct MeleeStrike {
    hitbox: Hitbox,
    is_combo: bool,
}

impl MeleeStrike {
    #[must_use]
    pub(crate) const fn hitbox(self) -> Hitbox {
        self.hitbox
    }

    /// Whether this strike was started inside an active combo window, so the
    /// hit should deal bonus damage and push further.
    #[must_use]
    pub(crate) const fn is_combo(self) -> bool {
        self.is_combo
    }
}

/// Tracks ability cooldown and a short visual-active window independently from
/// held movement actions. Attacks require a new semantic press edge.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub(crate) struct MeleeAttackState {
    cooldown_ticks: u8,
    flash_ticks: u8,
    combo_count: u8,
    combo_window_ticks: u8,
}

impl MeleeAttackState {
    /// Reconstitutes a saved melee-attack state.
    #[must_use]
    pub(crate) const fn from_parts(
        cooldown_ticks: u8,
        flash_ticks: u8,
        combo_count: u8,
        combo_window_ticks: u8,
    ) -> Self {
        Self {
            cooldown_ticks,
            flash_ticks,
            combo_count,
            combo_window_ticks,
        }
    }

    #[must_use]
    pub(crate) const fn cooldown_ticks(self) -> u8 {
        self.cooldown_ticks
    }

    #[must_use]
    pub(crate) const fn flash_ticks(self) -> u8 {
        self.flash_ticks
    }

    #[must_use]
    pub(crate) const fn combo_count(self) -> u8 {
        self.combo_count
    }

    #[must_use]
    pub(crate) const fn combo_window_ticks(self) -> u8 {
        self.combo_window_ticks
    }

    pub(crate) fn advance_tick(&mut self) {
        self.cooldown_ticks = self.cooldown_ticks.saturating_sub(1);
        self.flash_ticks = self.flash_ticks.saturating_sub(1);
        if self.combo_window_ticks > 0 {
            self.combo_window_ticks = self.combo_window_ticks.saturating_sub(1);
            if self.combo_window_ticks == 0 {
                self.combo_count = 0;
            }
        }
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
        let is_combo = self.combo_window_ticks > 0 && self.combo_count > 0;
        self.cooldown_ticks = MELEE_COOLDOWN_TICKS;
        self.flash_ticks = MELEE_FLASH_TICKS;
        // The combo is only consumed on a successful hit; the window stays open
        // until then or until it expires.
        Some(MeleeStrike {
            hitbox: Hitbox::new(hitbox),
            is_combo,
        })
    }

    /// Call when a strike lands an actor. Starts or spends the combo window.
    pub(crate) fn on_hit(&mut self, was_combo: bool) {
        if was_combo {
            // Combo finisher is spent. The window stays open so the next
            // connecting hit starts a new chain instead of being a combo.
            self.combo_count = 0;
            self.combo_window_ticks = MELEE_COMBO_WINDOW_TICKS;
        } else {
            self.combo_count = 1;
            self.combo_window_ticks = MELEE_COMBO_WINDOW_TICKS;
        }
    }

    /// Call when a strike whiffs to drop the combo chain.
    pub(crate) fn clear_combo(&mut self) {
        self.combo_count = 0;
        self.combo_window_ticks = 0;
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
    fn combo_window_gives_bonus_on_second_strike_and_renews() {
        let position = WorldPos::from_logical_pixels(32, 32).unwrap();
        let mut attack = MeleeAttackState::default();
        let pressed = ActionState::from_pressed([SemanticAction::Attack]);

        // First strike starts the chain.
        let first = attack
            .try_start(pressed, position, Facing::Right)
            .expect("first strike");
        assert!(!first.is_combo());
        attack.on_hit(false);
        assert_eq!(attack.combo_count(), 1);
        assert_eq!(attack.combo_window_ticks(), MELEE_COMBO_WINDOW_TICKS);

        // Wait through the cooldown; the combo window stays open.
        for _ in 0..MELEE_COOLDOWN_TICKS {
            attack.advance_tick();
        }
        assert!(attack.combo_window_ticks() > 0);

        // Second strike is a combo, then the chain resets for the next one.
        let second = attack
            .try_start(pressed, position, Facing::Right)
            .expect("second strike");
        assert!(second.is_combo());
        attack.on_hit(true);
        assert_eq!(attack.combo_count(), 0);
        assert_eq!(attack.combo_window_ticks(), MELEE_COMBO_WINDOW_TICKS);

        // Cooldown expires inside the new combo window.
        for _ in 0..MELEE_COOLDOWN_TICKS {
            attack.advance_tick();
        }

        // A third connecting hit now starts a new chain instead of being a combo.
        let third = attack
            .try_start(pressed, position, Facing::Right)
            .expect("third strike");
        assert!(!third.is_combo());
    }

    #[test]
    fn combo_resets_on_miss_or_timeout() {
        let position = WorldPos::from_logical_pixels(32, 32).unwrap();
        let mut attack = MeleeAttackState::default();
        let pressed = ActionState::from_pressed([SemanticAction::Attack]);

        let first = attack
            .try_start(pressed, position, Facing::Right)
            .expect("first strike");
        assert!(!first.is_combo());
        attack.on_hit(false);
        assert_eq!(attack.combo_count(), 1);

        // A miss clears the combo.
        attack.clear_combo();
        assert_eq!(attack.combo_count(), 0);
        assert_eq!(attack.combo_window_ticks(), 0);

        // Cooldown expires before the next attack, so it is not a combo.
        let mut attack = MeleeAttackState::default();
        attack.on_hit(false);
        for _ in 0..MELEE_COMBO_WINDOW_TICKS {
            attack.advance_tick();
        }
        assert_eq!(attack.combo_count(), 0);
        let second = attack
            .try_start(pressed, position, Facing::Right)
            .expect("second strike");
        assert!(!second.is_combo());
    }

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
