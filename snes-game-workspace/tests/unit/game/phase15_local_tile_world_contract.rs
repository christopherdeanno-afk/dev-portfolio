//! Public semantic-tile world coverage for Pass 15.

use procedural_snes_plus_game::{
    game::LocalGameState,
    world::{coordinates::TileCoord, tiles::TileKind},
};

#[test]
fn local_world_snapshot_exposes_tile_roles_that_agree_with_collision() {
    let snapshot = LocalGameState::new().snapshot();
    let world = snapshot.world();

    assert_eq!(world.tile_kind(TileCoord::new(0, 0)), Some(TileKind::Wall));
    assert_eq!(world.tile_kind(TileCoord::new(3, 3)), Some(TileKind::Floor));
    assert_eq!(world.tile_kind(TileCoord::new(11, 3)), Some(TileKind::Wall));
    assert_eq!(world.tile_kind(TileCoord::new(-1, 0)), None);

    assert!(world.is_solid(TileCoord::new(0, 0)));
    assert!(!world.is_solid(TileCoord::new(3, 3)));
    assert!(world.is_solid(TileCoord::new(-1, 0)));
}
