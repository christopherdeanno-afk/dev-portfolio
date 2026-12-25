//! Typed damage-dealing shapes for deterministic local combat.

use crate::game::collision::narrowphase::AxisAlignedBox;

/// A fixed-point shape that can inflict damage when it intersects a matching
/// hurtbox. Damage amount and response remain in the owning ability/game code.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct Hitbox {
    bounds: AxisAlignedBox,
}

impl Hitbox {
    #[must_use]
    pub(crate) const fn new(bounds: AxisAlignedBox) -> Self {
        Self { bounds }
    }

    #[must_use]
    pub(crate) const fn bounds(self) -> AxisAlignedBox {
        self.bounds
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::world::coordinates::WorldPos;

    #[test]
    fn preserves_the_checked_fixed_point_shape() {
        let bounds = AxisAlignedBox::new(WorldPos::from_units(10, 20), 30, 40).unwrap();
        assert_eq!(Hitbox::new(bounds).bounds(), bounds);
    }
}
