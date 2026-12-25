//! Typed damage-receiving shapes for deterministic local combat.

use crate::game::collision::{hitboxes::Hitbox, narrowphase::AxisAlignedBox};

/// A fixed-point shape that may receive a hit. It does not decide damage,
/// immunity, target ownership, or presentation.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct Hurtbox {
    bounds: AxisAlignedBox,
}

impl Hurtbox {
    #[must_use]
    pub(crate) const fn new(bounds: AxisAlignedBox) -> Self {
        Self { bounds }
    }

    #[must_use]
    pub(crate) const fn bounds(self) -> AxisAlignedBox {
        self.bounds
    }

    #[must_use]
    pub(crate) fn is_hit_by(self, hitbox: Hitbox) -> bool {
        self.bounds.overlaps(hitbox.bounds())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::world::coordinates::WorldPos;

    #[test]
    fn reports_only_overlapping_hitboxes() {
        let hurtbox =
            Hurtbox::new(AxisAlignedBox::new(WorldPos::from_units(10, 10), 10, 10).unwrap());
        let touching =
            Hitbox::new(AxisAlignedBox::new(WorldPos::from_units(20, 10), 5, 5).unwrap());
        let overlapping =
            Hitbox::new(AxisAlignedBox::new(WorldPos::from_units(19, 10), 5, 5).unwrap());

        assert!(!hurtbox.is_hit_by(touching));
        assert!(hurtbox.is_hit_by(overlapping));
    }
}
