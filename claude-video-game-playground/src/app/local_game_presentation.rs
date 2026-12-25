//! Application-owned composition from a local-game snapshot to pure rendering.
//!
//! This sits above both game and renderer owners. The renderer remains
//! domain-neutral and the platform sees only the resulting command frame.

use crate::{
    game::{
        LOCAL_ENEMY_SPRITE_HEIGHT_PIXELS, LOCAL_ENEMY_SPRITE_WIDTH_PIXELS, LocalGameSnapshot,
        player::movement::{PLAYER_SPRITE_HEIGHT_PIXELS, PLAYER_SPRITE_WIDTH_PIXELS},
    },
    rendering::{
        Camera, LOGICAL_TILE_SIZE, LOGICAL_VIEWPORT_HEIGHT, LOGICAL_VIEWPORT_WIDTH, LogicalRect,
        PresentationFrame, PresentationFrameBuilder, RenderLayer, Rgba, RuntimeArtFrame,
        SpriteDraw, TileDraw,
    },
    world::coordinates::TileCoord,
};

/// Projects the local deterministic test world without mutating it.  The
/// starter art is deliberately a bounded presentation proof, not a claim that
/// this code-owned fixture has authored terrain or actor identities.
#[must_use]
pub fn frame_from_local_game(snapshot: &LocalGameSnapshot) -> PresentationFrame {
    const BACKDROP: Rgba = Rgba::opaque(18, 24, 40);
    const FLOOR_A: Rgba = Rgba::opaque(48, 62, 76);
    const FLOOR_B: Rgba = Rgba::opaque(55, 70, 82);
    const WALL: Rgba = Rgba::opaque(30, 41, 50);
    const AVATAR: Rgba = Rgba::opaque(104, 198, 255);
    const ENEMY: Rgba = Rgba::opaque(220, 88, 88);
    const ATTACK_FLASH: Rgba = Rgba::opaque(255, 232, 140);

    let camera = camera_for_snapshot(snapshot);
    let mut frame = PresentationFrameBuilder::new(camera);
    let world = snapshot.world();
    for tile_y in 0..world.height_tiles() {
        for tile_x in 0..world.width_tiles() {
            let (color, art) = match world.tile_kind(TileCoord::new(tile_x, tile_y)) {
                Some(crate::world::tiles::TileKind::Wall) => (WALL, RuntimeArtFrame::DungeonWall),
                Some(crate::world::tiles::TileKind::Floor) if (tile_x + tile_y) % 2 == 0 => {
                    (FLOOR_A, RuntimeArtFrame::DungeonFloor)
                }
                Some(crate::world::tiles::TileKind::Floor) | None => {
                    (FLOOR_B, RuntimeArtFrame::DungeonFloor)
                }
            };
            let _submitted = frame.add_tile(TileDraw::with_art(
                RenderLayer::Terrain,
                LogicalRect::new(
                    tile_x * LOGICAL_TILE_SIZE,
                    tile_y * LOGICAL_TILE_SIZE,
                    LOGICAL_TILE_SIZE as u32,
                    LOGICAL_TILE_SIZE as u32,
                ),
                color,
                art,
            ));
        }
    }

    let (player_x, player_y) = snapshot.player().position().logical_pixels_floor();
    let player_x = visual_i32(player_x);
    let player_y = visual_i32(player_y);
    let submitted = frame.add_sprite(SpriteDraw::with_art(
        RenderLayer::Actors,
        LogicalRect::new(
            player_x,
            player_y,
            PLAYER_SPRITE_WIDTH_PIXELS,
            PLAYER_SPRITE_HEIGHT_PIXELS,
        ),
        AVATAR,
        RuntimeArtFrame::PlayerAdventurer,
    ));
    debug_assert!(submitted);

    for enemy in snapshot.enemies() {
        let (enemy_x, enemy_y) = enemy.position().logical_pixels_floor();
        let enemy_x = visual_i32(enemy_x);
        let enemy_y = visual_i32(enemy_y);
        let submitted = frame.add_sprite(SpriteDraw::with_art(
            RenderLayer::Actors,
            LogicalRect::new(
                enemy_x,
                enemy_y,
                LOCAL_ENEMY_SPRITE_WIDTH_PIXELS,
                LOCAL_ENEMY_SPRITE_HEIGHT_PIXELS,
            ),
            ENEMY,
            RuntimeArtFrame::EncounterMarker,
        ));
        debug_assert!(submitted);
    }

    if snapshot.player_is_attacking() {
        let flash = match snapshot.player().facing() {
            crate::game::player::movement::Facing::Up => {
                LogicalRect::new(player_x + 2, player_y - 8, 8, 5)
            }
            crate::game::player::movement::Facing::Down => {
                LogicalRect::new(player_x + 2, player_y + 14, 8, 5)
            }
            crate::game::player::movement::Facing::Left => {
                LogicalRect::new(player_x - 8, player_y + 3, 5, 8)
            }
            crate::game::player::movement::Facing::Right => {
                LogicalRect::new(player_x + 12, player_y + 3, 5, 8)
            }
        };
        let submitted =
            frame.add_sprite(SpriteDraw::new(RenderLayer::Effects, flash, ATTACK_FLASH));
        debug_assert!(submitted);
    }

    add_local_status_feedback(&mut frame, snapshot);

    frame.finish(BACKDROP)
}

/// Adds only screen-space feedback derived from the immutable local snapshot.
///
/// These geometric indicators intentionally avoid a final HUD theme, font,
/// icons, localization, or content-owned vocabulary. They make the bounded
/// local combat fixture legible while retaining a clean replacement seam for
/// the eventual UI and asset pipelines.
fn add_local_status_feedback(frame: &mut PresentationFrameBuilder, snapshot: &LocalGameSnapshot) {
    const PANEL: Rgba = Rgba::opaque(13, 18, 28);
    const HEALTH_FULL: Rgba = Rgba::opaque(220, 82, 86);
    const HEALTH_EMPTY: Rgba = Rgba::opaque(76, 49, 57);
    const DEFEAT_PANEL: Rgba = Rgba::opaque(72, 25, 40);
    const DEFEAT_ACCENT: Rgba = Rgba::opaque(238, 158, 88);
    const RETRY_INDICATOR: Rgba = Rgba::opaque(180, 202, 220);
    const HEALTH_PIP_WIDTH: u32 = 6;
    const HEALTH_PIP_HEIGHT: u32 = 6;
    const HEALTH_PIP_STRIDE: i32 = 9;
    const STATUS_X: i32 = 6;
    const STATUS_Y: i32 = 6;

    let health = snapshot.player_health();
    let maximum = i32::from(health.maximum());
    let panel_width = maximum
        .saturating_mul(HEALTH_PIP_STRIDE)
        .saturating_add(6)
        .max(12) as u32;
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(STATUS_X - 3, STATUS_Y - 3, panel_width, 12),
        PANEL,
    );
    for index in 0..maximum {
        let color = if index < i32::from(health.current()) {
            HEALTH_FULL
        } else {
            HEALTH_EMPTY
        };
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(
                STATUS_X + index.saturating_mul(HEALTH_PIP_STRIDE),
                STATUS_Y,
                HEALTH_PIP_WIDTH,
                HEALTH_PIP_HEIGHT,
            ),
            color,
        );
    }

    if snapshot.phase() == crate::game::LocalSessionPhase::Defeated {
        // A clear, intentionally text-free defeat plaque. The finished game's
        // typography, localized retry prompt, and checkpoint semantics remain
        // separate work; this exposes the already-existing local phase.
        let panel_x = LOGICAL_VIEWPORT_WIDTH / 2 - 48;
        let panel_y = LOGICAL_VIEWPORT_HEIGHT / 2 - 16;
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(panel_x, panel_y, 96, 32),
            DEFEAT_PANEL,
        );
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(panel_x + 8, panel_y + 7, 80, 4),
            DEFEAT_ACCENT,
        );
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(panel_x + 28, panel_y + 18, 40, 6),
            RETRY_INDICATOR,
        );
    }
}

fn camera_for_snapshot(snapshot: &LocalGameSnapshot) -> Camera {
    let world = snapshot.world();
    let world_width = world.width_tiles().saturating_mul(LOGICAL_TILE_SIZE);
    let world_height = world.height_tiles().saturating_mul(LOGICAL_TILE_SIZE);
    let (player_x, player_y) = snapshot.player().position().logical_pixels_floor();
    let desired_x = visual_i32(player_x).saturating_sub(LOGICAL_VIEWPORT_WIDTH / 2);
    let desired_y = visual_i32(player_y).saturating_sub(LOGICAL_VIEWPORT_HEIGHT / 2);
    let max_x = world_width.saturating_sub(LOGICAL_VIEWPORT_WIDTH).max(0);
    let max_y = world_height.saturating_sub(LOGICAL_VIEWPORT_HEIGHT).max(0);
    Camera::new(
        desired_x.clamp(0, max_x),
        desired_y.clamp(0, max_y),
        LOGICAL_VIEWPORT_WIDTH as u32,
        LOGICAL_VIEWPORT_HEIGHT as u32,
    )
}

fn visual_i32(value: i64) -> i32 {
    value.clamp(i64::from(i32::MIN), i64::from(i32::MAX)) as i32
}
