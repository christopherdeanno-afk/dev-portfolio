//! Read-only diagnostic presentation for a generated Valdoth expedition.
//!
//! This draws the linked overworld route and dungeon floor as compact semantic
//! mini-maps. The static preview intentionally does not resolve final terrain
//! art, place a player or actors, or claim that it is playable gameplay. The
//! active-session projection can show authored population markers and bounded
//! generated-session combat diagnostics.

use crate::{
    game::expedition_session::{ExpeditionSessionPhase, GeneratedExpeditionSessionSnapshot},
    generation::overworld::GeneratedExpeditionPreview,
    rendering::{
        Camera, LOGICAL_VIEWPORT_HEIGHT, LOGICAL_VIEWPORT_WIDTH, LogicalRect, PresentationFrame,
        PresentationFrameBuilder, RenderLayer, Rgba, RuntimeArtFrame, SpriteDraw, TileDraw,
    },
    world::{
        coordinates::TileCoord,
        tiles::{TileGrid, TileKind},
    },
};

const OVERWORLD_ORIGIN_X: i32 = 6;
const OVERWORLD_ORIGIN_Y: i32 = 42;
const OVERWORLD_TILE_SIZE: i32 = 4;
const DUNGEON_ORIGIN_X: i32 = 158;
const DUNGEON_ORIGIN_Y: i32 = 10;
const DUNGEON_TILE_SIZE: i32 = 2;

/// Projects an immutable generated expedition as a renderer-neutral diagnostic
/// frame. Color is deliberately temporary; the selected visual requirement ID
/// remains on the generated floor for a future content-to-asset resolver.
#[must_use]
pub fn frame_from_generated_expedition(preview: &GeneratedExpeditionPreview) -> PresentationFrame {
    const BACKDROP: Rgba = Rgba::opaque(9, 12, 19);
    const PANEL: Rgba = Rgba::opaque(19, 26, 32);
    const PANEL_TRIM: Rgba = Rgba::opaque(72, 86, 92);
    const OVERWORLD_FLOOR_A: Rgba = Rgba::opaque(69, 101, 75);
    const OVERWORLD_FLOOR_B: Rgba = Rgba::opaque(82, 117, 82);
    const DUNGEON_FLOOR_A: Rgba = Rgba::opaque(88, 82, 70);
    const DUNGEON_FLOOR_B: Rgba = Rgba::opaque(110, 101, 82);
    const TOWN_MARKER: Rgba = Rgba::opaque(110, 204, 151);
    const ENTRANCE_MARKER: Rgba = Rgba::opaque(195, 116, 224);
    const DESCENT_MARKER: Rgba = Rgba::opaque(236, 188, 78);

    let mut frame = PresentationFrameBuilder::new(Camera::new(
        0,
        0,
        LOGICAL_VIEWPORT_WIDTH as u32,
        LOGICAL_VIEWPORT_HEIGHT as u32,
    ));
    frame.add_screen_rect(
        RenderLayer::Background,
        LogicalRect::new(2, 36, 164, 106),
        PANEL,
    );
    frame.add_screen_rect(
        RenderLayer::Background,
        LogicalRect::new(154, 4, 164, 172),
        PANEL,
    );
    frame.add_screen_rect(RenderLayer::Ui, LogicalRect::new(2, 36, 164, 2), PANEL_TRIM);
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(154, 4, 164, 2),
        PANEL_TRIM,
    );

    add_floor_grid(
        &mut frame,
        preview.overworld().tiles(),
        OVERWORLD_ORIGIN_X,
        OVERWORLD_ORIGIN_Y,
        OVERWORLD_TILE_SIZE,
        OVERWORLD_FLOOR_A,
        OVERWORLD_FLOOR_B,
    );
    add_floor_grid(
        &mut frame,
        preview.dungeon().tiles(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        DUNGEON_FLOOR_A,
        DUNGEON_FLOOR_B,
    );
    add_marker(
        &mut frame,
        preview.overworld().town_anchor(),
        OVERWORLD_ORIGIN_X,
        OVERWORLD_ORIGIN_Y,
        OVERWORLD_TILE_SIZE,
        TOWN_MARKER,
    );
    add_marker(
        &mut frame,
        preview.overworld().dungeon_entrance(),
        OVERWORLD_ORIGIN_X,
        OVERWORLD_ORIGIN_Y,
        OVERWORLD_TILE_SIZE,
        ENTRANCE_MARKER,
    );
    add_marker(
        &mut frame,
        preview.dungeon().entrance(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        ENTRANCE_MARKER,
    );
    add_marker(
        &mut frame,
        preview.dungeon().descent(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        DESCENT_MARKER,
    );

    frame.finish(BACKDROP)
}

/// Projects the active area of a generated expedition session. This is a
/// read-only camera/presentation projection: the game session retains all
/// player motion, collision, transition, and completion authority.
#[must_use]
pub fn frame_from_generated_expedition_session(
    snapshot: GeneratedExpeditionSessionSnapshot<'_>,
) -> PresentationFrame {
    const BACKDROP: Rgba = Rgba::opaque(11, 14, 22);
    const OVERWORLD_FLOOR_A: Rgba = Rgba::opaque(56, 91, 65);
    const OVERWORLD_FLOOR_B: Rgba = Rgba::opaque(67, 107, 75);
    const OVERWORLD_WALL: Rgba = Rgba::opaque(25, 49, 42);
    const DUNGEON_FLOOR_A: Rgba = Rgba::opaque(80, 74, 62);
    const DUNGEON_FLOOR_B: Rgba = Rgba::opaque(96, 88, 71);
    const DUNGEON_WALL: Rgba = Rgba::opaque(34, 33, 38);
    const PLAYER: Rgba = Rgba::opaque(110, 202, 255);
    const ENTRANCE: Rgba = Rgba::opaque(190, 104, 225);
    const DESCENT: Rgba = Rgba::opaque(242, 196, 84);
    const OVERWORLD_STRIP: Rgba = Rgba::opaque(76, 157, 103);
    const DUNGEON_STRIP: Rgba = Rgba::opaque(142, 104, 169);
    const COMPLETE_PANEL: Rgba = Rgba::opaque(57, 72, 111);
    const DEFEATED_PANEL: Rgba = Rgba::opaque(82, 45, 57);

    let camera = camera_for_session(snapshot);
    let mut frame = PresentationFrameBuilder::new(camera);
    let (floor_a, floor_b, wall, objective_color, strip_color, floor_art, wall_art) =
        match snapshot.phase() {
            ExpeditionSessionPhase::ExploringOverworld => (
                OVERWORLD_FLOOR_A,
                OVERWORLD_FLOOR_B,
                OVERWORLD_WALL,
                ENTRANCE,
                OVERWORLD_STRIP,
                RuntimeArtFrame::OverworldGrass,
                None,
            ),
            ExpeditionSessionPhase::ExploringDungeonFloorOne
            | ExpeditionSessionPhase::FloorOneComplete
            | ExpeditionSessionPhase::PlayerDefeated => (
                DUNGEON_FLOOR_A,
                DUNGEON_FLOOR_B,
                DUNGEON_WALL,
                DESCENT,
                DUNGEON_STRIP,
                RuntimeArtFrame::DungeonFloor,
                Some(RuntimeArtFrame::DungeonWall),
            ),
        };
    add_visible_tile_grid(
        &mut frame,
        snapshot.tiles(),
        camera,
        floor_a,
        floor_b,
        wall,
        floor_art,
        wall_art,
    );
    let objective = snapshot.objective();
    let _submitted = frame.add_sprite(SpriteDraw::new(
        RenderLayer::WorldDetail,
        LogicalRect::new(
            objective.x() * crate::rendering::LOGICAL_TILE_SIZE,
            objective.y() * crate::rendering::LOGICAL_TILE_SIZE,
            crate::rendering::LOGICAL_TILE_SIZE as u32,
            crate::rendering::LOGICAL_TILE_SIZE as u32,
        ),
        objective_color,
    ));

    for actor in snapshot.active_floor_actors() {
        let (body, trim) = encounter_marker_colors(actor.role());
        let tile = actor.tile();
        let world_x = tile.x() * crate::rendering::LOGICAL_TILE_SIZE;
        let world_y = tile.y() * crate::rendering::LOGICAL_TILE_SIZE;
        let submitted = frame.add_sprite(SpriteDraw::with_art(
            RenderLayer::Actors,
            LogicalRect::new(world_x, world_y, 16, 16),
            body,
            RuntimeArtFrame::EncounterMarker,
        ));
        debug_assert!(submitted);
        let submitted = frame.add_sprite(SpriteDraw::new(
            RenderLayer::Actors,
            LogicalRect::new(world_x + 3, world_y + 12, 10, 2),
            trim,
        ));
        debug_assert!(submitted);
    }

    let (player_x, player_y) = snapshot.player().position().logical_pixels_floor();
    let player_x = visual_i32(player_x);
    let player_y = visual_i32(player_y);
    let submitted = frame.add_sprite(SpriteDraw::with_art(
        RenderLayer::Actors,
        LogicalRect::new(
            player_x,
            player_y,
            crate::game::player::movement::PLAYER_SPRITE_WIDTH_PIXELS,
            crate::game::player::movement::PLAYER_SPRITE_HEIGHT_PIXELS,
        ),
        PLAYER,
        RuntimeArtFrame::PlayerAdventurer,
    ));
    debug_assert!(submitted);
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(0, 0, LOGICAL_VIEWPORT_WIDTH as u32, 3),
        strip_color,
    );
    add_session_minimap(&mut frame, snapshot, floor_a, objective_color);
    if snapshot.phase() == ExpeditionSessionPhase::FloorOneComplete {
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(
                LOGICAL_VIEWPORT_WIDTH / 2 - 50,
                LOGICAL_VIEWPORT_HEIGHT / 2 - 12,
                100,
                24,
            ),
            COMPLETE_PANEL,
        );
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(
                LOGICAL_VIEWPORT_WIDTH / 2 - 34,
                LOGICAL_VIEWPORT_HEIGHT / 2 - 3,
                68,
                6,
            ),
            DESCENT,
        );
    } else if snapshot.phase() == ExpeditionSessionPhase::PlayerDefeated {
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(
                LOGICAL_VIEWPORT_WIDTH / 2 - 50,
                LOGICAL_VIEWPORT_HEIGHT / 2 - 12,
                100,
                24,
            ),
            DEFEATED_PANEL,
        );
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(
                LOGICAL_VIEWPORT_WIDTH / 2 - 34,
                LOGICAL_VIEWPORT_HEIGHT / 2 - 3,
                68,
                6,
            ),
            Rgba::opaque(230, 118, 116),
        );
    }
    frame.finish(BACKDROP)
}

fn encounter_marker_colors(role: &str) -> (Rgba, Rgba) {
    match role {
        "frontline" => (Rgba::opaque(177, 78, 68), Rgba::opaque(247, 172, 128)),
        "flanker" | "ambusher" => (Rgba::opaque(137, 80, 159), Rgba::opaque(222, 146, 239)),
        "ranged_control" => (Rgba::opaque(181, 124, 52), Rgba::opaque(255, 212, 125)),
        "hazard_support" => (Rgba::opaque(70, 154, 144), Rgba::opaque(143, 236, 216)),
        _ => (Rgba::opaque(151, 94, 111), Rgba::opaque(235, 177, 195)),
    }
}

fn add_floor_grid(
    frame: &mut PresentationFrameBuilder,
    tiles: &TileGrid,
    origin_x: i32,
    origin_y: i32,
    tile_size: i32,
    first_floor_color: Rgba,
    second_floor_color: Rgba,
) {
    for tile_y in 0..tiles.height_tiles() {
        for tile_x in 0..tiles.width_tiles() {
            if tiles.tile_kind(TileCoord::new(tile_x, tile_y)) != Some(TileKind::Floor) {
                continue;
            }
            let color = if (tile_x + tile_y) % 2 == 0 {
                first_floor_color
            } else {
                second_floor_color
            };
            let _submitted = frame.add_tile(TileDraw::new(
                RenderLayer::Terrain,
                LogicalRect::new(
                    origin_x + tile_x * tile_size,
                    origin_y + tile_y * tile_size,
                    tile_size as u32,
                    tile_size as u32,
                ),
                color,
            ));
        }
    }
}

fn add_marker(
    frame: &mut PresentationFrameBuilder,
    tile: TileCoord,
    origin_x: i32,
    origin_y: i32,
    tile_size: i32,
    color: Rgba,
) {
    frame.add_screen_rect(
        RenderLayer::Actors,
        LogicalRect::new(
            origin_x + tile.x() * tile_size,
            origin_y + tile.y() * tile_size,
            tile_size as u32,
            tile_size as u32,
        ),
        color,
    );
}

fn add_visible_tile_grid(
    frame: &mut PresentationFrameBuilder,
    tiles: &TileGrid,
    camera: Camera,
    floor_a: Rgba,
    floor_b: Rgba,
    wall: Rgba,
    floor_art: RuntimeArtFrame,
    wall_art: Option<RuntimeArtFrame>,
) {
    let (camera_x, camera_y) = camera.world_origin();
    let (viewport_width, viewport_height) = camera.viewport_size();
    let tile_size = crate::rendering::LOGICAL_TILE_SIZE;
    let start_x = camera_x.div_euclid(tile_size).clamp(0, tiles.width_tiles());
    let start_y = camera_y
        .div_euclid(tile_size)
        .clamp(0, tiles.height_tiles());
    let end_x = (camera_x + viewport_width as i32)
        .div_euclid(tile_size)
        .saturating_add(2)
        .clamp(0, tiles.width_tiles());
    let end_y = (camera_y + viewport_height as i32)
        .div_euclid(tile_size)
        .saturating_add(2)
        .clamp(0, tiles.height_tiles());
    for tile_y in start_y..end_y {
        for tile_x in start_x..end_x {
            let (color, art) = match tiles.tile_kind(TileCoord::new(tile_x, tile_y)) {
                Some(TileKind::Floor) if (tile_x + tile_y) % 2 == 0 => (floor_a, Some(floor_art)),
                Some(TileKind::Floor) => (floor_b, Some(floor_art)),
                Some(TileKind::Wall) | None => (wall, wall_art),
            };
            let tile = match art {
                Some(art) => TileDraw::with_art(
                    RenderLayer::Terrain,
                    LogicalRect::new(
                        tile_x * tile_size,
                        tile_y * tile_size,
                        tile_size as u32,
                        tile_size as u32,
                    ),
                    color,
                    art,
                ),
                None => TileDraw::new(
                    RenderLayer::Terrain,
                    LogicalRect::new(
                        tile_x * tile_size,
                        tile_y * tile_size,
                        tile_size as u32,
                        tile_size as u32,
                    ),
                    color,
                ),
            };
            let _submitted = frame.add_tile(tile);
        }
    }
}

/// Adds a compact full-area diagnostic minimap so the bounded playable slice
/// remains navigable before the finished map/UI vocabulary exists.
fn add_session_minimap(
    frame: &mut PresentationFrameBuilder,
    snapshot: GeneratedExpeditionSessionSnapshot<'_>,
    floor_color: Rgba,
    objective_color: Rgba,
) {
    const PANEL: Rgba = Rgba::opaque(14, 18, 27);
    const TRIM: Rgba = Rgba::opaque(117, 129, 143);
    const PLAYER: Rgba = Rgba::opaque(180, 236, 255);
    let tiles = snapshot.tiles();
    let scale = if tiles.width_tiles() <= 40 && tiles.height_tiles() <= 40 {
        2
    } else {
        1
    };
    let map_width = tiles.width_tiles() * scale;
    let map_height = tiles.height_tiles() * scale;
    let origin_x = LOGICAL_VIEWPORT_WIDTH - map_width - 7;
    let origin_y = 7;
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(
            origin_x - 3,
            origin_y - 3,
            (map_width + 6) as u32,
            (map_height + 6) as u32,
        ),
        PANEL,
    );
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(origin_x - 3, origin_y - 3, (map_width + 6) as u32, 1),
        TRIM,
    );
    for tile_y in 0..tiles.height_tiles() {
        for tile_x in 0..tiles.width_tiles() {
            if tiles.tile_kind(TileCoord::new(tile_x, tile_y)) != Some(TileKind::Floor) {
                continue;
            }
            frame.add_screen_rect(
                RenderLayer::Ui,
                LogicalRect::new(
                    origin_x + tile_x * scale,
                    origin_y + tile_y * scale,
                    scale as u32,
                    scale as u32,
                ),
                floor_color,
            );
        }
    }
    for actor in snapshot.active_floor_actors() {
        let tile = actor.tile();
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(
                origin_x + tile.x() * scale,
                origin_y + tile.y() * scale,
                scale as u32,
                scale as u32,
            ),
            Rgba::opaque(236, 117, 104),
        );
    }
    for (tile, color) in [
        (Some(snapshot.objective()), objective_color),
        (snapshot.player_tile(), PLAYER),
    ] {
        let Some(tile) = tile else {
            continue;
        };
        frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(
                origin_x + tile.x() * scale,
                origin_y + tile.y() * scale,
                scale as u32,
                scale as u32,
            ),
            color,
        );
    }
}

fn camera_for_session(snapshot: GeneratedExpeditionSessionSnapshot<'_>) -> Camera {
    let tiles = snapshot.tiles();
    let world_width = tiles
        .width_tiles()
        .saturating_mul(crate::rendering::LOGICAL_TILE_SIZE);
    let world_height = tiles
        .height_tiles()
        .saturating_mul(crate::rendering::LOGICAL_TILE_SIZE);
    let (player_x, player_y) = snapshot.player().position().logical_pixels_floor();
    let desired_x = visual_i32(player_x).saturating_sub(LOGICAL_VIEWPORT_WIDTH / 2);
    let desired_y = visual_i32(player_y).saturating_sub(LOGICAL_VIEWPORT_HEIGHT / 2);
    Camera::new(
        desired_x.clamp(0, world_width.saturating_sub(LOGICAL_VIEWPORT_WIDTH).max(0)),
        desired_y.clamp(
            0,
            world_height.saturating_sub(LOGICAL_VIEWPORT_HEIGHT).max(0),
        ),
        LOGICAL_VIEWPORT_WIDTH as u32,
        LOGICAL_VIEWPORT_HEIGHT as u32,
    )
}

fn visual_i32(value: i64) -> i32 {
    value.clamp(i64::from(i32::MIN), i64::from(i32::MAX)) as i32
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{
        game::expedition_session::GeneratedExpeditionSession,
        generation::{
            master_seed::MasterSeed,
            overworld::{ValdothExpeditionPreviewGenerator, ValdothPass08Catalog},
        },
        rendering::DrawCommand,
    };

    #[test]
    fn generated_expedition_frame_contains_both_floor_maps_and_all_markers() {
        let catalog = ValdothPass08Catalog::load_development().expect("catalog loads");
        let preview = ValdothExpeditionPreviewGenerator::default()
            .generate(&catalog, MasterSeed::from_bytes([0x19; 32]), 1)
            .expect("preview generates");

        let frame = frame_from_generated_expedition(&preview);

        assert_eq!(
            frame.commands().first(),
            Some(&DrawCommand::Clear(Rgba::opaque(9, 12, 19)))
        );
        assert!(
            frame
                .commands()
                .iter()
                .any(|command| matches!(command, DrawCommand::Tile { .. }))
        );
        assert_eq!(
            frame
                .commands()
                .iter()
                .filter(|command| matches!(
                    command,
                    DrawCommand::FillRect {
                        layer: RenderLayer::Actors,
                        ..
                    }
                ))
                .count(),
            4
        );
    }

    #[test]
    fn playable_expedition_projection_is_read_only_and_shows_map_player_and_goal() {
        let catalog = ValdothPass08Catalog::load_development().expect("catalog loads");
        let world = ValdothExpeditionPreviewGenerator::default()
            .generate(&catalog, MasterSeed::from_bytes([0x20; 32]), 1)
            .expect("preview generates")
            .into_runtime_world();
        let session = GeneratedExpeditionSession::new(world).expect("session starts");
        let before = session.snapshot();
        let before_player = before.player();
        let before_tick = before.tick();

        let frame = frame_from_generated_expedition_session(session.snapshot());

        assert!(
            frame
                .commands()
                .iter()
                .any(|command| matches!(command, DrawCommand::Tile { .. }))
        );
        assert!(frame.commands().iter().any(|command| matches!(
            command,
            DrawCommand::Sprite {
                layer: RenderLayer::Actors,
                ..
            }
        )));
        assert!(frame.commands().iter().any(|command| matches!(
            command,
            DrawCommand::FillRect {
                layer: RenderLayer::Ui,
                ..
            }
        )));
        let after = session.snapshot();
        assert_eq!(after.player(), before_player);
        assert_eq!(after.tick(), before_tick);
    }
}
