//! Pure collision queries between fixed-point bodies and semantic tile grids.
//!
//! The query is shared by the bounded code-owned fixture and generated
//! expedition sessions. It owns no player, actor, generator, asset, or save
//! policy; out-of-bounds cells are explicitly solid.

use crate::{
    game::collision::narrowphase::AxisAlignedBox,
    world::{
        coordinates::{TileCoord, WorldPos},
        tiles::{TileGrid, TileKind},
    },
};

/// Returns true when a body overlaps a Wall cell or lies outside the grid.
#[must_use]
pub fn collides_with_solid_tiles(tiles: &TileGrid, bounds: AxisAlignedBox) -> bool {
    let first = bounds.origin().tile_floor();
    let last = WorldPos::from_units(
        bounds.max_exclusive_x_units() - 1,
        bounds.max_exclusive_y_units() - 1,
    )
    .tile_floor();
    let (Some(first), Some(last)) = (first, last) else {
        return true;
    };
    for y in first.y()..=last.y() {
        for x in first.x()..=last.x() {
            if tiles.tile_kind(TileCoord::new(x, y)) != Some(TileKind::Floor) {
                return true;
            }
        }
    }
    false
}
