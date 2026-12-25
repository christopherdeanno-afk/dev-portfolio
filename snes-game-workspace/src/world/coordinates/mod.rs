//! Canonical fixed-point world coordinates for deterministic simulation.

/// One logical presentation pixel expressed in simulation units.
pub const WORLD_UNITS_PER_LOGICAL_PIXEL: i64 = 256;
/// The accepted tile size in logical pixels.
pub const LOGICAL_PIXELS_PER_TILE: i64 = 16;
/// One 16x16 logical-pixel tile expressed in simulation units.
pub const WORLD_UNITS_PER_TILE: i64 = WORLD_UNITS_PER_LOGICAL_PIXEL * LOGICAL_PIXELS_PER_TILE;

/// A signed tile-grid coordinate. It is never a screen coordinate.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub struct TileCoord {
    x: i32,
    y: i32,
}

impl TileCoord {
    #[must_use]
    pub const fn new(x: i32, y: i32) -> Self {
        Self { x, y }
    }

    #[must_use]
    pub const fn x(self) -> i32 {
        self.x
    }

    #[must_use]
    pub const fn y(self) -> i32 {
        self.y
    }
}

/// A position in fixed-point world units. Simulation does not store screen
/// pixels, so rendering remains a read-only projection of this value.
#[derive(Clone, Copy, Debug, Eq, Hash, PartialEq)]
pub struct WorldPos {
    x_units: i64,
    y_units: i64,
}

impl WorldPos {
    #[must_use]
    pub const fn from_units(x_units: i64, y_units: i64) -> Self {
        Self { x_units, y_units }
    }

    #[must_use]
    pub fn from_logical_pixels(x_pixels: i64, y_pixels: i64) -> Option<Self> {
        Some(Self::from_units(
            x_pixels.checked_mul(WORLD_UNITS_PER_LOGICAL_PIXEL)?,
            y_pixels.checked_mul(WORLD_UNITS_PER_LOGICAL_PIXEL)?,
        ))
    }

    #[must_use]
    pub fn from_tile(tile: TileCoord) -> Option<Self> {
        Some(Self::from_units(
            i64::from(tile.x).checked_mul(WORLD_UNITS_PER_TILE)?,
            i64::from(tile.y).checked_mul(WORLD_UNITS_PER_TILE)?,
        ))
    }

    #[must_use]
    pub const fn x_units(self) -> i64 {
        self.x_units
    }

    #[must_use]
    pub const fn y_units(self) -> i64 {
        self.y_units
    }

    /// Converts with Euclidean-floor rounding. This makes the behavior for
    /// positions just left/up of the origin explicit and stable.
    #[must_use]
    pub fn logical_pixels_floor(self) -> (i64, i64) {
        (
            self.x_units.div_euclid(WORLD_UNITS_PER_LOGICAL_PIXEL),
            self.y_units.div_euclid(WORLD_UNITS_PER_LOGICAL_PIXEL),
        )
    }

    #[must_use]
    pub fn tile_floor(self) -> Option<TileCoord> {
        let tile_x = self.x_units.div_euclid(WORLD_UNITS_PER_TILE);
        let tile_y = self.y_units.div_euclid(WORLD_UNITS_PER_TILE);
        Some(TileCoord::new(
            i32::try_from(tile_x).ok()?,
            i32::try_from(tile_y).ok()?,
        ))
    }

    #[must_use]
    pub fn checked_offset(self, delta: WorldDelta) -> Option<Self> {
        Some(Self::from_units(
            self.x_units.checked_add(delta.x_units)?,
            self.y_units.checked_add(delta.y_units)?,
        ))
    }
}

/// A signed fixed-point displacement.
#[derive(Clone, Copy, Debug, Default, Eq, Hash, PartialEq)]
pub struct WorldDelta {
    x_units: i64,
    y_units: i64,
}

impl WorldDelta {
    #[must_use]
    pub const fn from_units(x_units: i64, y_units: i64) -> Self {
        Self { x_units, y_units }
    }

    #[must_use]
    pub const fn x_units(self) -> i64 {
        self.x_units
    }

    #[must_use]
    pub const fn y_units(self) -> i64 {
        self.y_units
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn coordinate_units_and_floor_policy_are_explicit() {
        assert_eq!(WORLD_UNITS_PER_TILE, 4096);
        assert_eq!(
            WorldPos::from_logical_pixels(-1, 2)
                .expect("small logical coordinates fit")
                .logical_pixels_floor(),
            (-1, 2)
        );
        assert_eq!(
            WorldPos::from_units(-1, 4096).tile_floor(),
            Some(TileCoord::new(-1, 1))
        );
    }

    #[test]
    fn coordinate_overflow_is_reported_without_wrapping() {
        assert_eq!(WorldPos::from_logical_pixels(i64::MAX, 0), None);
        assert_eq!(
            WorldPos::from_units(i64::MAX, 0).checked_offset(WorldDelta::from_units(1, 0)),
            None
        );
    }
}
