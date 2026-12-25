//! Exact axis-aligned overlap tests for fixed-point gameplay collision.

use crate::world::coordinates::WorldPos;

/// A non-empty, half-open axis-aligned box in fixed-point world units.
/// Touching edges are intentionally not overlaps, which prevents a player
/// resting against a wall from being considered embedded in it.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct AxisAlignedBox {
    origin: WorldPos,
    width_units: i64,
    height_units: i64,
}

impl AxisAlignedBox {
    #[must_use]
    pub fn new(origin: WorldPos, width_units: i64, height_units: i64) -> Option<Self> {
        if width_units <= 0 || height_units <= 0 {
            return None;
        }
        origin.x_units().checked_add(width_units)?;
        origin.y_units().checked_add(height_units)?;
        Some(Self {
            origin,
            width_units,
            height_units,
        })
    }

    #[must_use]
    pub const fn origin(self) -> WorldPos {
        self.origin
    }

    #[must_use]
    pub const fn width_units(self) -> i64 {
        self.width_units
    }

    #[must_use]
    pub const fn height_units(self) -> i64 {
        self.height_units
    }

    #[must_use]
    pub fn max_exclusive_x_units(self) -> i64 {
        self.origin
            .x_units()
            .checked_add(self.width_units)
            .expect("AxisAlignedBox construction validates the x extent")
    }

    #[must_use]
    pub fn max_exclusive_y_units(self) -> i64 {
        self.origin
            .y_units()
            .checked_add(self.height_units)
            .expect("AxisAlignedBox construction validates the y extent")
    }

    #[must_use]
    pub fn overlaps(self, other: Self) -> bool {
        self.origin.x_units() < other.max_exclusive_x_units()
            && self.max_exclusive_x_units() > other.origin.x_units()
            && self.origin.y_units() < other.max_exclusive_y_units()
            && self.max_exclusive_y_units() > other.origin.y_units()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn touching_a_wall_edge_is_not_penetration() {
        let left = AxisAlignedBox::new(WorldPos::from_units(0, 0), 10, 10).unwrap();
        let right = AxisAlignedBox::new(WorldPos::from_units(10, 0), 10, 10).unwrap();
        let overlap = AxisAlignedBox::new(WorldPos::from_units(9, 0), 10, 10).unwrap();

        assert!(!left.overlaps(right));
        assert!(left.overlaps(overlap));
    }

    #[test]
    fn rejects_empty_or_overflowing_boxes() {
        assert!(AxisAlignedBox::new(WorldPos::from_units(0, 0), 0, 1).is_none());
        assert!(AxisAlignedBox::new(WorldPos::from_units(i64::MAX, 0), 1, 1).is_none());
    }
}
