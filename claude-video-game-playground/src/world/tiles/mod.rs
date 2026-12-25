//! Deterministic semantic tile-grid primitives.
//!
//! A tile kind describes only world meaning used by the current local fixture.
//! It is not a texture coordinate, tileset frame, authored content ID, or an
//! asset pipeline replacement.

use std::fmt;

use crate::world::coordinates::TileCoord;

/// Semantic role of one tile in the bounded local-world fixture.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum TileKind {
    Floor,
    Wall,
}

impl TileKind {
    #[must_use]
    pub const fn is_solid(self) -> bool {
        matches!(self, Self::Wall)
    }
}

/// Construction failure for a deterministic semantic tile grid.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum TileGridError {
    NonPositiveDimensions,
    CapacityOverflow,
}

impl fmt::Display for TileGridError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::NonPositiveDimensions => {
                write!(formatter, "tile-grid dimensions must both be positive")
            }
            Self::CapacityOverflow => write!(formatter, "tile-grid capacity overflowed"),
        }
    }
}

impl std::error::Error for TileGridError {}

/// Row-major semantic tiles with explicit bounds.
///
/// The grid owns no graphics, content identifiers, persistent world identity,
/// or generation rules. Its deterministic cell order makes it a narrow target
/// for future room generation and tileset resolution.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct TileGrid {
    width_tiles: i32,
    height_tiles: i32,
    cells: Vec<TileKind>,
}

impl TileGrid {
    pub fn filled(
        width_tiles: i32,
        height_tiles: i32,
        kind: TileKind,
    ) -> Result<Self, TileGridError> {
        if width_tiles <= 0 || height_tiles <= 0 {
            return Err(TileGridError::NonPositiveDimensions);
        }
        let cell_count = i64::from(width_tiles)
            .checked_mul(i64::from(height_tiles))
            .and_then(|count| usize::try_from(count).ok())
            .ok_or(TileGridError::CapacityOverflow)?;
        Ok(Self {
            width_tiles,
            height_tiles,
            cells: vec![kind; cell_count],
        })
    }

    #[must_use]
    pub const fn width_tiles(&self) -> i32 {
        self.width_tiles
    }

    #[must_use]
    pub const fn height_tiles(&self) -> i32 {
        self.height_tiles
    }

    /// Returns `None` for coordinates outside this grid.
    #[must_use]
    pub fn tile_kind(&self, tile: TileCoord) -> Option<TileKind> {
        self.index_of(tile).map(|index| self.cells[index])
    }

    /// Changes one in-bounds cell and reports whether it was present.
    pub fn set_tile_kind(&mut self, tile: TileCoord, kind: TileKind) -> bool {
        let Some(index) = self.index_of(tile) else {
            return false;
        };
        self.cells[index] = kind;
        true
    }

    fn index_of(&self, tile: TileCoord) -> Option<usize> {
        if tile.x() < 0
            || tile.y() < 0
            || tile.x() >= self.width_tiles
            || tile.y() >= self.height_tiles
        {
            return None;
        }
        Some(tile.y() as usize * self.width_tiles as usize + tile.x() as usize)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn row_major_cells_preserve_explicit_semantic_kinds() {
        let mut grid = TileGrid::filled(3, 2, TileKind::Floor).unwrap();
        assert!(grid.set_tile_kind(TileCoord::new(2, 1), TileKind::Wall));

        assert_eq!(grid.tile_kind(TileCoord::new(0, 0)), Some(TileKind::Floor));
        assert_eq!(grid.tile_kind(TileCoord::new(2, 1)), Some(TileKind::Wall));
        assert!(TileKind::Wall.is_solid());
        assert!(!TileKind::Floor.is_solid());
    }

    #[test]
    fn bounds_and_dimensions_are_explicit() {
        assert_eq!(
            TileGrid::filled(0, 1, TileKind::Floor),
            Err(TileGridError::NonPositiveDimensions)
        );
        let mut grid = TileGrid::filled(2, 2, TileKind::Floor).unwrap();
        assert_eq!(grid.tile_kind(TileCoord::new(-1, 0)), None);
        assert_eq!(grid.tile_kind(TileCoord::new(2, 0)), None);
        assert!(!grid.set_tile_kind(TileCoord::new(0, 2), TileKind::Wall));
    }
}
