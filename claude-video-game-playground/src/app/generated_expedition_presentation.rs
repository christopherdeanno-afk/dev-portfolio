//! Read-only diagnostic presentation for a generated Valdoth expedition.
//!
//! This draws the linked overworld route and dungeon floor as compact semantic
//! mini-maps. The static preview resolves the bounded generated demo-art bundle
//! but still does not place a player or actors or claim that it is playable
//! gameplay. The active-session projection can show authored population
//! markers and bounded generated-session combat diagnostics.

use crate::{
    app::save_menu::{SaveMenu, add_save_menu_overlay},
    game::{
        expedition_session::{
            ActorBehaviorRole, ExpeditionSessionPhase, GeneratedExpeditionSessionSnapshot,
        },
        player::{health::HealthSnapshot, movement::Facing},
    },
    generation::overworld::GeneratedExpeditionPreview,
    rendering::{
        Camera, IsometricCamera, LOGICAL_VIEWPORT_HEIGHT, LOGICAL_VIEWPORT_WIDTH, LogicalPoint,
        LogicalRect, PresentationFrame, PresentationFrameBuilder, QuadDraw, RenderLayer, Rgba,
        RuntimeArtFrame, SpriteDraw, TileDraw,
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
/// frame. The generated demo art is presentation-only; the selected visual
/// requirement ID remains on the generated floor for a future content-to-asset
/// resolver.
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
        RuntimeArtFrame::OverworldGrass,
    );
    add_floor_grid(
        &mut frame,
        preview.dungeon().tiles(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        DUNGEON_FLOOR_A,
        DUNGEON_FLOOR_B,
        RuntimeArtFrame::ReferenceDungeonFloorA,
    );
    add_wall_grid(
        &mut frame,
        preview.dungeon().tiles(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        RuntimeArtFrame::ReferenceDungeonWallA,
    );
    add_static_dungeon_decorations(
        &mut frame,
        preview.dungeon().tiles(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        preview.semantic_slice().region_slot,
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
    add_art_marker(
        &mut frame,
        preview.dungeon().entrance(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        Rgba::opaque(190, 104, 225),
        RuntimeArtFrame::ReferenceDoor,
    );
    add_art_marker(
        &mut frame,
        preview.dungeon().descent(),
        DUNGEON_ORIGIN_X,
        DUNGEON_ORIGIN_Y,
        DUNGEON_TILE_SIZE,
        Rgba::opaque(242, 196, 84),
        RuntimeArtFrame::ReferenceDescent,
    );

    frame.finish(BACKDROP)
}

/// Projects the active area of a generated expedition session. This is a
/// read-only camera/presentation projection: the game session retains all
/// player motion, collision, transition, and completion authority.
#[must_use]
pub fn frame_from_generated_expedition_session(
    snapshot: GeneratedExpeditionSessionSnapshot<'_>,
    save_menu: Option<&SaveMenu>,
) -> PresentationFrame {
    const BACKDROP: Rgba = Rgba::opaque(11, 14, 22);
    const OVERWORLD_FLOOR_A: Rgba = Rgba::opaque(56, 91, 65);
    const OVERWORLD_FLOOR_B: Rgba = Rgba::opaque(67, 107, 75);
    const OVERWORLD_WALL: Rgba = Rgba::opaque(25, 49, 42);
    const DUNGEON_FLOOR_A: Rgba = Rgba::opaque(62, 56, 48);
    const DUNGEON_FLOOR_B: Rgba = Rgba::opaque(70, 63, 52);
    const DUNGEON_WALL: Rgba = Rgba::opaque(24, 27, 34);
    const PLAYER: Rgba = Rgba::opaque(110, 202, 255);
    const ENTRANCE: Rgba = Rgba::opaque(190, 104, 225);
    const DESCENT: Rgba = Rgba::opaque(242, 196, 84);
    const OVERWORLD_STRIP: Rgba = Rgba::opaque(42, 78, 57);
    const DUNGEON_STRIP: Rgba = Rgba::opaque(61, 47, 31);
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
                Some(RuntimeArtFrame::OverworldGrass),
                None,
            ),
            ExpeditionSessionPhase::ExploringDungeonFloorOne
            | ExpeditionSessionPhase::FloorOneComplete
            | ExpeditionSessionPhase::ExploringDungeonFloorTwo
            | ExpeditionSessionPhase::FloorTwoComplete
            | ExpeditionSessionPhase::PlayerDefeated
            | ExpeditionSessionPhase::LastStand => (
                DUNGEON_FLOOR_A,
                DUNGEON_FLOOR_B,
                DUNGEON_WALL,
                DESCENT,
                DUNGEON_STRIP,
                Some(RuntimeArtFrame::ReferenceDungeonFloorA),
                Some(RuntimeArtFrame::ReferenceDungeonWallA),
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
    if matches!(
        snapshot.area(),
        crate::world::world_state::ExpeditionArea::DungeonFloorOne
            | crate::world::world_state::ExpeditionArea::DungeonFloorTwo
    ) {
        add_dungeon_decorations(&mut frame, snapshot.tiles(), camera, snapshot.region_slot());
    }
    let objective = snapshot.objective();
    let objective_rect = LogicalRect::new(
        objective.x() * crate::rendering::LOGICAL_TILE_SIZE,
        objective.y() * crate::rendering::LOGICAL_TILE_SIZE,
        crate::rendering::LOGICAL_TILE_SIZE as u32,
        crate::rendering::LOGICAL_TILE_SIZE as u32,
    );
    if matches!(
        snapshot.area(),
        crate::world::world_state::ExpeditionArea::DungeonFloorOne
            | crate::world::world_state::ExpeditionArea::DungeonFloorTwo
    ) {
        let _ = frame.add_sprite(SpriteDraw::with_art(
            RenderLayer::WorldDetail,
            objective_rect,
            objective_color,
            RuntimeArtFrame::ReferenceDescent,
        ));
    } else {
        let _ = frame.add_sprite(SpriteDraw::new(
            RenderLayer::WorldDetail,
            objective_rect,
            objective_color,
        ));
    }
    if let Some(loot) = snapshot.floor_one_loot() {
        let (reward, trim) = loot_presentation_colors(loot.rarity_ref(), loot.category());
        let objective_x = objective.x() * crate::rendering::LOGICAL_TILE_SIZE;
        let objective_y = objective.y() * crate::rendering::LOGICAL_TILE_SIZE;
        let _ = frame.add_sprite(SpriteDraw::with_art(
            RenderLayer::WorldDetail,
            LogicalRect::new(objective_x, objective_y - 1, 16, 16),
            reward,
            RuntimeArtFrame::ReferenceChest,
        ));
        let _ = frame.add_sprite(SpriteDraw::new(
            RenderLayer::Effects,
            LogicalRect::new(objective_x + 4, objective_y + 1, 8, 2),
            trim,
        ));
        if snapshot.tick() % 20 < 10 {
            let _ = frame.add_sprite(SpriteDraw::new(
                RenderLayer::Effects,
                LogicalRect::new(objective_x - 2, objective_y - 2, 3, 3),
                trim,
            ));
            let _ = frame.add_sprite(SpriteDraw::new(
                RenderLayer::Effects,
                LogicalRect::new(objective_x + 15, objective_y + 14, 3, 3),
                trim,
            ));
        }
    }

    for actor in snapshot.active_floor_actors() {
        let (body, trim) = encounter_marker_colors(actor.role(), actor.behavior_role());
        let tile = actor.tile();
        let world_x = tile.x() * crate::rendering::LOGICAL_TILE_SIZE;
        let world_y = tile.y() * crate::rendering::LOGICAL_TILE_SIZE;

        // Attack telegraph: a bright pulsing outline that appears while an
        // enemy is winding up a melee attack. The wind-up lasts several ticks,
        // giving the player a readable warning before the damage resolves.
        if actor.attack_telegraph_ticks() > 0 {
            let pulse = if snapshot.tick() % 8 < 4 {
                Rgba::opaque(255, 100, 60)
            } else {
                Rgba::opaque(255, 160, 100)
            };
            let _ = frame.add_sprite(SpriteDraw::new(
                RenderLayer::Actors,
                LogicalRect::new(world_x - 2, world_y - 2, 20, 20),
                pulse,
            ));
        }

        let _ = frame.add_sprite(SpriteDraw::with_art(
            RenderLayer::Actors,
            LogicalRect::new(world_x - 4, world_y - 6, 24, 24),
            body,
            reference_enemy_art(actor.role()),
        ));
        let _ = frame.add_sprite(SpriteDraw::new(
            RenderLayer::Actors,
            LogicalRect::new(world_x + 3, world_y + 12, 10, 2),
            trim,
        ));

        // Health bar above the enemy marker so damage and remaining HP are
        // visible during the first real playable slice.
        add_health_bar(&mut frame, actor.health(), world_x - 4, world_y - 8, 24);

        // Cooldown/lock dot: any positive stun (melee cooldown or hit stun)
        // makes the actor unable to act, so show a small grey lock indicator.
        if actor.stun_ticks_remaining() > 0 {
            let _ = frame.add_sprite(SpriteDraw::new(
                RenderLayer::Actors,
                LogicalRect::new(world_x + 12, world_y + 12, 3, 3),
                Rgba::opaque(120, 140, 160),
            ));
        }
    }

    let (player_x, player_y) = snapshot.player().position().logical_pixels_floor();
    let player_x = visual_i32(player_x);
    let player_y = visual_i32(player_y);

    // Hit-stun flash: the player turns bright white for a short window after
    // taking damage, and a red screen bar shows the remaining invulnerability.
    let invulnerability = snapshot.player_health().invulnerability_ticks();
    let player_color = if invulnerability > 0 {
        Rgba::opaque(255, 255, 255)
    } else {
        PLAYER
    };
    let player_art = if matches!(
        snapshot.area(),
        crate::world::world_state::ExpeditionArea::DungeonFloorOne
            | crate::world::world_state::ExpeditionArea::DungeonFloorTwo
    ) {
        reference_player_art(snapshot.player().facing(), snapshot.player_is_attacking())
    } else {
        RuntimeArtFrame::PlayerAdventurer
    };
    let _ = frame.add_sprite(SpriteDraw::with_art(
        RenderLayer::Actors,
        LogicalRect::new(player_x - 4, player_y - 6, 24, 24),
        player_color,
        player_art,
    ));

    if invulnerability > 0 {
        // This matches the current GENERATED_PLAYER_CONTACT_IMMUNITY_TICKS.
        const IMMUNITY_TICKS: u16 = 30;
        let flash_width = (LOGICAL_VIEWPORT_WIDTH as u32 * u32::from(invulnerability))
            / u32::from(IMMUNITY_TICKS);
        let _ = frame.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(0, 0, flash_width, 3),
            Rgba::opaque(180, 40, 40),
        );
    }

    // Attack flash so the player can see when a melee press actually fires,
    // even if it misses or the enemy is just outside the hitbox.
    if snapshot.player_is_attacking() {
        add_attack_arc(&mut frame, snapshot.player().facing(), player_x, player_y);
    }

    // The player health bar lives in the HUD; the sprite stays uncluttered so
    // its silhouette and attack pose remain readable at the 3x window scale.
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(0, 0, LOGICAL_VIEWPORT_WIDTH as u32, 3),
        strip_color,
    );
    let health = snapshot.player_health();
    let health_width =
        (48_u32 * u32::from(health.current())).div_euclid(u32::from(health.maximum()).max(1));
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(8, 7, 54, 5),
        Rgba::opaque(19, 22, 29),
    );
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(11, 9, health_width, 1),
        if health.current() == health.maximum() {
            Rgba::opaque(104, 218, 119)
        } else {
            Rgba::opaque(231, 166, 79)
        },
    );
    let inventory = snapshot.inventory();
    if !inventory.is_empty() {
        let (item_color, trim) = loot_presentation_colors(
            inventory.rarity_ref().unwrap_or_default(),
            inventory.category().unwrap_or_default(),
        );
        frame.add_screen_rect(RenderLayer::Ui, LogicalRect::new(7, 7, 20, 20), trim);
        frame.add_screen_rect(RenderLayer::Ui, LogicalRect::new(9, 9, 16, 16), item_color);
        frame.add_screen_rect(RenderLayer::Ui, LogicalRect::new(11, 11, 12, 3), trim);
    }
    add_session_minimap(&mut frame, snapshot, floor_a, objective_color);
    if matches!(
        snapshot.phase(),
        ExpeditionSessionPhase::FloorOneComplete | ExpeditionSessionPhase::FloorTwoComplete
    ) {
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
        // The pulsing square is the confirm-to-replay affordance. The chest
        // icon above the descent marker identifies the authored reward even in
        // builds that do not yet ship a bitmap font.
        if snapshot.tick() % 20 < 10 {
            frame.add_screen_rect(
                RenderLayer::Ui,
                LogicalRect::new(
                    LOGICAL_VIEWPORT_WIDTH / 2 - 4,
                    LOGICAL_VIEWPORT_HEIGHT / 2 + 20,
                    8,
                    8,
                ),
                Rgba::opaque(255, 228, 128),
            );
        }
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

        // Blinking "press confirm to retry" indicator. No text is available yet,
        // so a small white square below the panel signals that the game is
        // waiting for input and can be restarted.
        if snapshot.tick() % 20 < 10 {
            frame.add_screen_rect(
                RenderLayer::Ui,
                LogicalRect::new(
                    LOGICAL_VIEWPORT_WIDTH / 2 - 4,
                    LOGICAL_VIEWPORT_HEIGHT / 2 + 20,
                    8,
                    8,
                ),
                Rgba::opaque(220, 220, 220),
            );
        }
    }
    if let Some(menu) = save_menu {
        add_save_menu_overlay(&mut frame, menu);
    }
    frame.finish(BACKDROP)
}

fn add_health_bar(
    frame: &mut PresentationFrameBuilder,
    health: HealthSnapshot,
    world_x: i32,
    world_y: i32,
    max_width: u32,
) {
    let current = u32::from(health.current());
    let maximum = u32::from(health.maximum()).max(1);
    let width = (max_width * current).div_euclid(maximum).max(1);
    let color = if current >= maximum {
        Rgba::opaque(80, 220, 120)
    } else if current * 2 >= maximum {
        Rgba::opaque(230, 210, 100)
    } else {
        Rgba::opaque(230, 90, 90)
    };
    let _ = frame.add_sprite(SpriteDraw::new(
        RenderLayer::Actors,
        LogicalRect::new(world_x, world_y, width, 2),
        color,
    ));
}

fn add_attack_arc(
    frame: &mut PresentationFrameBuilder,
    facing: Facing,
    world_x: i32,
    world_y: i32,
) {
    const EDGE: Rgba = Rgba::opaque(255, 170, 67);
    const CORE: Rgba = Rgba::opaque(255, 236, 151);
    let segments = match facing {
        Facing::Up => [
            LogicalRect::new(world_x - 5, world_y - 9, 3, 7),
            LogicalRect::new(world_x - 1, world_y - 13, 3, 8),
            LogicalRect::new(world_x + 4, world_y - 15, 7, 3),
        ],
        Facing::Down => [
            LogicalRect::new(world_x - 5, world_y + 18, 3, 7),
            LogicalRect::new(world_x - 1, world_y + 21, 3, 8),
            LogicalRect::new(world_x + 4, world_y + 26, 7, 3),
        ],
        Facing::Left => [
            LogicalRect::new(world_x - 9, world_y - 5, 7, 3),
            LogicalRect::new(world_x - 13, world_y - 1, 8, 3),
            LogicalRect::new(world_x - 15, world_y + 4, 3, 7),
        ],
        Facing::Right => [
            LogicalRect::new(world_x + 18, world_y - 5, 7, 3),
            LogicalRect::new(world_x + 21, world_y - 1, 8, 3),
            LogicalRect::new(world_x + 26, world_y + 4, 3, 7),
        ],
    };
    for (index, rect) in segments.into_iter().enumerate() {
        let _ = frame.add_sprite(SpriteDraw::new(
            RenderLayer::Effects,
            rect,
            if index == 1 { CORE } else { EDGE },
        ));
    }
}

fn encounter_marker_colors(role: &str, behavior: ActorBehaviorRole) -> (Rgba, Rgba) {
    let body = match role {
        "frontline" => Rgba::opaque(177, 78, 68),
        "flanker" | "ambusher" => Rgba::opaque(137, 80, 159),
        "ranged_control" => Rgba::opaque(181, 124, 52),
        "hazard_support" => Rgba::opaque(70, 154, 144),
        _ => Rgba::opaque(151, 94, 111),
    };
    // Trim color now signals the authored behavior role, making distinct enemy
    // patterns readable during the first real playable combat slice.
    let trim = match behavior {
        ActorBehaviorRole::TelegraphThenCommit => Rgba::opaque(255, 80, 80),
        ActorBehaviorRole::RetreatAndReset => Rgba::opaque(80, 220, 120),
        ActorBehaviorRole::RouteDenial => Rgba::opaque(80, 160, 255),
        ActorBehaviorRole::BaitAndCounter => Rgba::opaque(255, 220, 80),
        ActorBehaviorRole::ForcedReposition => Rgba::opaque(180, 120, 255),
        ActorBehaviorRole::Chase => Rgba::opaque(235, 177, 195),
    };
    (body, trim)
}

fn loot_presentation_colors(rarity_ref: &str, category: &str) -> (Rgba, Rgba) {
    let trim = if rarity_ref.contains("legend") || rarity_ref.contains("myth") {
        Rgba::opaque(255, 188, 70)
    } else if rarity_ref.contains("rare") {
        Rgba::opaque(120, 190, 255)
    } else if rarity_ref.contains("uncommon") {
        Rgba::opaque(110, 225, 150)
    } else {
        Rgba::opaque(218, 218, 190)
    };
    let body = if category.contains("weapon") {
        Rgba::opaque(190, 92, 78)
    } else if category.contains("armor") {
        Rgba::opaque(92, 132, 190)
    } else if category.contains("consum") {
        Rgba::opaque(108, 176, 116)
    } else {
        Rgba::opaque(166, 116, 190)
    };
    (body, trim)
}

fn reference_floor_art(
    base: Option<RuntimeArtFrame>,
    tile_x: i32,
    tile_y: i32,
) -> Option<RuntimeArtFrame> {
    match base {
        Some(RuntimeArtFrame::ReferenceDungeonFloorA) => Some(
            match (tile_x.wrapping_mul(7) + tile_y.wrapping_mul(3)).rem_euclid(5) {
                0 => RuntimeArtFrame::ReferenceDungeonFloorA,
                1 => RuntimeArtFrame::ReferenceDungeonFloorB,
                2 => RuntimeArtFrame::ReferenceDungeonFloorC,
                3 => RuntimeArtFrame::ReferenceDungeonFloorD,
                // The fifth intake swatch has a strong horizontal seam. Keep
                // it in the static art sheet, but use the clean first swatch
                // for live tiles so the floor reads as stone instead of a
                // repeated scanline.
                _ => RuntimeArtFrame::ReferenceDungeonFloorA,
            },
        ),
        other => other,
    }
}

fn reference_wall_art(
    base: Option<RuntimeArtFrame>,
    tile_x: i32,
    tile_y: i32,
) -> Option<RuntimeArtFrame> {
    match base {
        Some(RuntimeArtFrame::ReferenceDungeonWallA) => Some(
            match (tile_x.wrapping_mul(5) + tile_y.wrapping_mul(11)).rem_euclid(3) {
                0 => RuntimeArtFrame::ReferenceDungeonWallA,
                1 => RuntimeArtFrame::ReferenceDungeonWallB,
                _ => RuntimeArtFrame::ReferenceDungeonWallC,
            },
        ),
        other => other,
    }
}

fn reference_player_art(facing: Facing, attacking: bool) -> RuntimeArtFrame {
    if attacking {
        return RuntimeArtFrame::ReferencePlayerAttack;
    }
    match facing {
        Facing::Up => RuntimeArtFrame::ReferencePlayerBack,
        Facing::Down => RuntimeArtFrame::ReferencePlayerFront,
        Facing::Left | Facing::Right => RuntimeArtFrame::ReferencePlayerSide,
    }
}

fn reference_enemy_art(role: &str) -> RuntimeArtFrame {
    match role {
        "flanker" | "ambusher" => RuntimeArtFrame::ReferenceEnemySide,
        "ranged_control" => RuntimeArtFrame::ReferenceEnemyAttack,
        "hazard_support" => RuntimeArtFrame::ReferenceEnemyBack,
        _ => RuntimeArtFrame::ReferenceEnemyFront,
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
    art: RuntimeArtFrame,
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
            let _submitted = frame.add_tile(TileDraw::with_art(
                RenderLayer::Terrain,
                LogicalRect::new(
                    origin_x + tile_x * tile_size,
                    origin_y + tile_y * tile_size,
                    tile_size as u32,
                    tile_size as u32,
                ),
                color,
                reference_floor_art(Some(art), tile_x, tile_y).unwrap_or(art),
            ));
        }
    }
}

fn add_wall_grid(
    frame: &mut PresentationFrameBuilder,
    tiles: &TileGrid,
    origin_x: i32,
    origin_y: i32,
    tile_size: i32,
    art: RuntimeArtFrame,
) {
    for tile_y in 0..tiles.height_tiles() {
        for tile_x in 0..tiles.width_tiles() {
            if tiles.tile_kind(TileCoord::new(tile_x, tile_y)) != Some(TileKind::Wall) {
                continue;
            }
            let _ = frame.add_tile(TileDraw::with_art(
                RenderLayer::Terrain,
                LogicalRect::new(
                    origin_x + tile_x * tile_size,
                    origin_y + tile_y * tile_size,
                    tile_size as u32,
                    tile_size as u32,
                ),
                Rgba::opaque(34, 33, 38),
                reference_wall_art(Some(art), tile_x, tile_y).unwrap_or(art),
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

fn add_art_marker(
    frame: &mut PresentationFrameBuilder,
    tile: TileCoord,
    origin_x: i32,
    origin_y: i32,
    tile_size: i32,
    tint: Rgba,
    art: RuntimeArtFrame,
) {
    let _ = frame.add_sprite(SpriteDraw::with_art(
        RenderLayer::Actors,
        LogicalRect::new(
            origin_x + tile.x() * tile_size,
            origin_y + tile.y() * tile_size,
            tile_size as u32,
            tile_size as u32,
        ),
        tint,
        art,
    ));
}

fn add_visible_tile_grid(
    frame: &mut PresentationFrameBuilder,
    tiles: &TileGrid,
    camera: Camera,
    floor_a: Rgba,
    floor_b: Rgba,
    wall: Rgba,
    floor_art: Option<RuntimeArtFrame>,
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
                Some(TileKind::Floor) if (tile_x + tile_y) % 2 == 0 => {
                    (floor_a, reference_floor_art(floor_art, tile_x, tile_y))
                }
                Some(TileKind::Floor) => (floor_b, reference_floor_art(floor_art, tile_x, tile_y)),
                Some(TileKind::Wall) | None => (wall, reference_wall_art(wall_art, tile_x, tile_y)),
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

/// Adds deterministic presentation props to the full generated dungeon. The
/// geometry remains authoritative in `TileGrid`; these props are a stable
/// visual pass derived from tile coordinates and never affect collision,
/// generation, or saves.
fn add_dungeon_decorations(
    frame: &mut PresentationFrameBuilder,
    tiles: &TileGrid,
    camera: Camera,
    region_slot: u8,
) {
    let (camera_x, camera_y) = camera.world_origin();
    let tile_size = crate::rendering::LOGICAL_TILE_SIZE;
    let start_x = camera_x.div_euclid(tile_size).clamp(1, tiles.width_tiles());
    let start_y = camera_y
        .div_euclid(tile_size)
        .clamp(1, tiles.height_tiles());
    let end_x = (camera_x + camera.viewport_size().0 as i32)
        .div_euclid(tile_size)
        .saturating_add(2)
        .clamp(1, tiles.width_tiles().saturating_sub(1));
    let end_y = (camera_y + camera.viewport_size().1 as i32)
        .div_euclid(tile_size)
        .saturating_add(2)
        .clamp(1, tiles.height_tiles().saturating_sub(1));

    for tile_y in start_y..end_y {
        for tile_x in start_x..end_x {
            let tile = TileCoord::new(tile_x, tile_y);
            if tiles.tile_kind(tile) != Some(TileKind::Floor)
                || tiles.tile_kind(TileCoord::new(tile_x, tile_y - 1)) != Some(TileKind::Wall)
            {
                continue;
            }
            let hash = tile_x * 31 + tile_y * 17 + i32::from(region_slot) * 13;
            let art = if hash.rem_euclid(11) == 0 {
                RuntimeArtFrame::ReferenceWallTorch
            } else if hash.rem_euclid(29) == 0 {
                RuntimeArtFrame::ReferenceTorch
            } else {
                continue;
            };
            let _ = frame.add_sprite(SpriteDraw::with_art(
                RenderLayer::WorldDetail,
                LogicalRect::new(
                    tile_x * tile_size,
                    tile_y * tile_size,
                    tile_size as u32,
                    tile_size as u32,
                ),
                Rgba::opaque(255, 190, 96),
                art,
            ));
        }
    }

    for tile_y in start_y..end_y {
        for tile_x in start_x..end_x {
            let tile = TileCoord::new(tile_x, tile_y);
            if tiles.tile_kind(tile) != Some(TileKind::Floor)
                || tiles.tile_kind(TileCoord::new(tile_x, tile_y - 1)) == Some(TileKind::Wall)
            {
                continue;
            }
            let hash = tile_x * 19 + tile_y * 23 + i32::from(region_slot) * 7;
            let (art, tint) = match hash.rem_euclid(43) {
                0 => (
                    RuntimeArtFrame::ReferencePillar,
                    Rgba::opaque(186, 177, 153),
                ),
                1 | 2 => (RuntimeArtFrame::ReferenceBones, Rgba::opaque(224, 208, 171)),
                // The reference floor kit's full crack swatch is useful in
                // the static sheet, but its hard edge reads as a black bar
                // when layered over a live floor tile. Use the softer moss
                // swatch for the active camera and reserve the crack frame for
                // the static preview below.
                3 | 4 => (
                    RuntimeArtFrame::ReferenceFloorMoss,
                    Rgba::opaque(112, 145, 93),
                ),
                5 | 6 => (
                    RuntimeArtFrame::ReferenceFloorMoss,
                    Rgba::opaque(112, 145, 93),
                ),
                _ => continue,
            };
            let _ = frame.add_sprite(SpriteDraw::with_art(
                RenderLayer::WorldDetail,
                LogicalRect::new(
                    tile_x * tile_size,
                    tile_y * tile_size,
                    tile_size as u32,
                    tile_size as u32,
                ),
                tint,
                art,
            ));
        }
    }
}

/// Static-preview equivalent of [`add_dungeon_decorations`]. The preview uses
/// a two-pixel minimap tile scale, so it cannot share the session camera's
/// 16-pixel world projection. It follows the same coordinate hash and remains
/// presentation-only.
fn add_static_dungeon_decorations(
    frame: &mut PresentationFrameBuilder,
    tiles: &TileGrid,
    origin_x: i32,
    origin_y: i32,
    tile_size: i32,
    region_slot: u8,
) {
    for tile_y in 1..tiles.height_tiles().saturating_sub(1) {
        for tile_x in 1..tiles.width_tiles().saturating_sub(1) {
            let tile = TileCoord::new(tile_x, tile_y);
            if tiles.tile_kind(tile) != Some(TileKind::Floor) {
                continue;
            }
            let hash = tile_x * 31 + tile_y * 17 + i32::from(region_slot) * 13;
            let wall_above =
                tiles.tile_kind(TileCoord::new(tile_x, tile_y - 1)) == Some(TileKind::Wall);
            let (art, tint) = if wall_above && hash.rem_euclid(11) == 0 {
                (
                    RuntimeArtFrame::ReferenceWallTorch,
                    Rgba::opaque(255, 190, 96),
                )
            } else if wall_above && hash.rem_euclid(29) == 0 {
                (RuntimeArtFrame::ReferenceTorch, Rgba::opaque(255, 190, 96))
            } else if !wall_above {
                match hash.rem_euclid(43) {
                    0 => (
                        RuntimeArtFrame::ReferencePillar,
                        Rgba::opaque(186, 177, 153),
                    ),
                    1 | 2 => (RuntimeArtFrame::ReferenceBones, Rgba::opaque(224, 208, 171)),
                    3 | 4 => (
                        RuntimeArtFrame::ReferenceCrackedFloor,
                        Rgba::opaque(171, 157, 132),
                    ),
                    5 | 6 => (
                        RuntimeArtFrame::ReferenceFloorMoss,
                        Rgba::opaque(112, 145, 93),
                    ),
                    _ => continue,
                }
            } else {
                continue;
            };
            let _ = frame.add_sprite(SpriteDraw::with_art(
                RenderLayer::WorldDetail,
                LogicalRect::new(
                    origin_x + tile_x * tile_size,
                    origin_y + tile_y * tile_size,
                    tile_size as u32,
                    tile_size as u32,
                ),
                tint,
                art,
            ));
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
    const MAX_MAP_DIMENSION: i32 = 40;
    let source_width = tiles.width_tiles().max(1);
    let source_height = tiles.height_tiles().max(1);
    let map_width = if source_width >= source_height {
        MAX_MAP_DIMENSION
    } else {
        (MAX_MAP_DIMENSION * source_width / source_height).max(1)
    };
    let map_height = if source_height >= source_width {
        MAX_MAP_DIMENSION
    } else {
        (MAX_MAP_DIMENSION * source_height / source_width).max(1)
    };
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
                    origin_x + tile_x * map_width / source_width,
                    origin_y + tile_y * map_height / source_height,
                    ((tile_x + 1) * map_width / source_width - tile_x * map_width / source_width)
                        .max(1) as u32,
                    ((tile_y + 1) * map_height / source_height
                        - tile_y * map_height / source_height)
                        .max(1) as u32,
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
                origin_x + tile.x() * map_width / source_width,
                origin_y + tile.y() * map_height / source_height,
                ((tile.x() + 1) * map_width / source_width - tile.x() * map_width / source_width)
                    .max(1) as u32,
                ((tile.y() + 1) * map_height / source_height
                    - tile.y() * map_height / source_height)
                    .max(1) as u32,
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
                origin_x + tile.x() * map_width / source_width,
                origin_y + tile.y() * map_height / source_height,
                ((tile.x() + 1) * map_width / source_width - tile.x() * map_width / source_width)
                    .max(1) as u32,
                ((tile.y() + 1) * map_height / source_height
                    - tile.y() * map_height / source_height)
                    .max(1) as u32,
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

fn iso_wall_is_exposed(tiles: &TileGrid, tile_x: i32, tile_y: i32) -> bool {
    [
        TileCoord::new(tile_x.saturating_sub(1), tile_y),
        TileCoord::new(tile_x.saturating_add(1), tile_y),
        TileCoord::new(tile_x, tile_y.saturating_sub(1)),
        TileCoord::new(tile_x, tile_y.saturating_add(1)),
    ]
    .into_iter()
    .any(|neighbor| tiles.tile_kind(neighbor) == Some(TileKind::Floor))
}

fn add_iso_outline(
    frame: &mut PresentationFrameBuilder,
    rect: LogicalRect,
    color: Rgba,
    layer: RenderLayer,
) {
    let thickness = 2_u32;
    frame.add_screen_rect(
        layer,
        LogicalRect::new(rect.x - 2, rect.y - 2, rect.width + 4, thickness),
        color,
    );
    frame.add_screen_rect(
        layer,
        LogicalRect::new(
            rect.x - 2,
            rect.y + rect.height as i32,
            rect.width + 4,
            thickness,
        ),
        color,
    );
    frame.add_screen_rect(
        layer,
        LogicalRect::new(rect.x - 2, rect.y - 2, thickness, rect.height + 4),
        color,
    );
    frame.add_screen_rect(
        layer,
        LogicalRect::new(
            rect.x + rect.width as i32,
            rect.y - 2,
            thickness,
            rect.height + 4,
        ),
        color,
    );
}

/// Isometric presentation for the combat slice.  This is intentionally a
/// second projection over the same session snapshot: simulation, collision,
/// saves, and generation remain square-grid and unchanged.  The custom path
/// gives each floor cell a textured diamond, raises wall faces, and keeps
/// actors/props upright as billboard sprites.
#[must_use]
pub fn frame_from_generated_expedition_session_isometric(
    snapshot: GeneratedExpeditionSessionSnapshot<'_>,
    save_menu: Option<&SaveMenu>,
) -> PresentationFrame {
    const BACKDROP: Rgba = Rgba::opaque(8, 11, 18);
    const FLOOR_A: Rgba = Rgba::opaque(92, 88, 72);
    const PLAYER: Rgba = Rgba::opaque(110, 202, 255);
    const DESCENT: Rgba = Rgba::opaque(242, 196, 84);
    const STRIP: Rgba = Rgba::opaque(55, 42, 28);

    let (player_x, player_y) = snapshot.player().position().logical_pixels_floor();
    let camera = IsometricCamera::new(
        visual_i32(player_x).saturating_add(8),
        visual_i32(player_y).saturating_add(8),
        LOGICAL_VIEWPORT_WIDTH as u32,
        LOGICAL_VIEWPORT_HEIGHT as u32,
    );
    let mut frame = PresentationFrameBuilder::new(Camera::new(
        0,
        0,
        LOGICAL_VIEWPORT_WIDTH as u32,
        LOGICAL_VIEWPORT_HEIGHT as u32,
    ));

    let tiles = snapshot.tiles();
    // The geometry builder culls against the logical viewport, so walking the
    // bounded 80×80 floor is deterministic and keeps the first prototype
    // simple. A later pass can derive a tighter diamond visibility window.
    for tile_y in 0..tiles.height_tiles() {
        for tile_x in 0..tiles.width_tiles() {
            let coord = TileCoord::new(tile_x, tile_y);
            let points = camera.project_floor_tile(tile_x, tile_y);
            let depth = i64::from(tile_x + tile_y) * 16;
            match tiles.tile_kind(coord) {
                Some(TileKind::Floor) => {
                    let art = reference_floor_art(
                        Some(RuntimeArtFrame::ReferenceDungeonFloorA),
                        tile_x,
                        tile_y,
                    )
                    .unwrap_or(RuntimeArtFrame::ReferenceDungeonFloorA);
                    let _ = frame.add_quad(QuadDraw::with_art(
                        RenderLayer::Terrain,
                        points,
                        depth,
                        // SDL geometry treats the vertex color as a texture
                        // multiplier. Keep the reference floor at full value
                        // so the hand-painted stone remains visible.
                        Rgba::opaque(255, 255, 255),
                        art,
                    ));
                }
                Some(TileKind::Wall) | None => {
                    if !iso_wall_is_exposed(tiles, tile_x, tile_y) {
                        continue;
                    }
                    let wall_art = reference_wall_art(
                        Some(RuntimeArtFrame::ReferenceDungeonWallA),
                        tile_x,
                        tile_y,
                    )
                    .unwrap_or(RuntimeArtFrame::ReferenceDungeonWallA);
                    let _ = frame.add_quad(QuadDraw::with_art(
                        RenderLayer::Terrain,
                        points,
                        depth,
                        Rgba::opaque(210, 210, 210),
                        wall_art,
                    ));
                    // Two short vertical faces turn a flat wall diamond into
                    // a readable raised block. They are deliberately modest so
                    // the pixel characters remain the visual focus.
                    const WALL_LIFT: i32 = 12;
                    let left_face = [
                        points[3],
                        points[2],
                        points[2].offset(0, WALL_LIFT),
                        points[3].offset(0, WALL_LIFT),
                    ];
                    let right_face = [
                        points[2],
                        points[1],
                        points[1].offset(0, WALL_LIFT),
                        points[2].offset(0, WALL_LIFT),
                    ];
                    let _ = frame.add_quad(QuadDraw::with_art(
                        RenderLayer::WorldDetail,
                        left_face,
                        depth.saturating_add(1),
                        Rgba::opaque(142, 142, 142),
                        wall_art,
                    ));
                    let _ = frame.add_quad(QuadDraw::with_art(
                        RenderLayer::WorldDetail,
                        right_face,
                        depth.saturating_add(2),
                        Rgba::opaque(112, 112, 112),
                        wall_art,
                    ));
                }
            }
        }
    }

    // Sparse, deterministic props make the geometry read as a place rather
    // than a mathematical grid. They never affect collision or generation.
    for tile_y in 1..tiles.height_tiles().saturating_sub(1) {
        for tile_x in 1..tiles.width_tiles().saturating_sub(1) {
            let tile = TileCoord::new(tile_x, tile_y);
            if tiles.tile_kind(tile) != Some(TileKind::Floor) {
                continue;
            }
            let hash = tile_x * 31 + tile_y * 17 + i32::from(snapshot.region_slot()) * 13;
            let art = match hash.rem_euclid(53) {
                0 => Some(RuntimeArtFrame::ReferenceWallTorch),
                1 => Some(RuntimeArtFrame::ReferenceTorch),
                2 => Some(RuntimeArtFrame::ReferenceBones),
                _ => None,
            };
            let Some(art) = art else { continue };
            let rect = camera.project_billboard(
                tile_x.saturating_mul(16).saturating_add(8),
                tile_y.saturating_mul(16).saturating_add(16),
                24,
                24,
            );
            let _ = frame.add_screen_sprite(SpriteDraw::with_art(
                RenderLayer::WorldDetail,
                rect,
                Rgba::opaque(255, 190, 96),
                art,
            ));
        }
    }

    let objective = snapshot.objective();
    if matches!(
        snapshot.area(),
        crate::world::world_state::ExpeditionArea::DungeonFloorOne
            | crate::world::world_state::ExpeditionArea::DungeonFloorTwo
    ) {
        let objective_rect = camera.project_billboard(
            objective.x().saturating_mul(16).saturating_add(8),
            objective.y().saturating_mul(16).saturating_add(16),
            32,
            32,
        );
        let _ = frame.add_screen_sprite(SpriteDraw::with_art(
            RenderLayer::WorldDetail,
            objective_rect,
            DESCENT,
            RuntimeArtFrame::ReferenceDescent,
        ));
    }

    for actor in snapshot.active_floor_actors() {
        let tile = actor.tile();
        let rect = camera.project_billboard(
            tile.x().saturating_mul(16).saturating_add(8),
            tile.y().saturating_mul(16).saturating_add(16),
            24,
            24,
        );
        let (body, trim) = encounter_marker_colors(actor.role(), actor.behavior_role());
        if actor.attack_telegraph_ticks() > 0 {
            add_iso_outline(
                &mut frame,
                rect,
                Rgba::opaque(255, 112, 72),
                RenderLayer::Actors,
            );
        }
        let _ = frame.add_screen_sprite(SpriteDraw::with_art(
            RenderLayer::Actors,
            rect,
            body,
            reference_enemy_art(actor.role()),
        ));
        let width = (24_u32 * u32::from(actor.health().current()))
            .div_euclid(u32::from(actor.health().maximum()).max(1))
            .max(1);
        let _ = frame.add_screen_rect(
            RenderLayer::Actors,
            LogicalRect::new(rect.x, rect.y - 3, width, 2),
            trim,
        );
    }

    let player_rect = camera.project_billboard(
        visual_i32(player_x).saturating_add(8),
        visual_i32(player_y).saturating_add(16),
        24,
        24,
    );
    let invulnerability = snapshot.player_health().invulnerability_ticks();
    let _ = frame.add_screen_sprite(SpriteDraw::with_art(
        RenderLayer::Actors,
        player_rect,
        if invulnerability > 0 {
            Rgba::opaque(255, 255, 255)
        } else {
            PLAYER
        },
        reference_player_art(snapshot.player().facing(), snapshot.player_is_attacking()),
    ));
    if snapshot.player_is_attacking() {
        let center = LogicalPoint::new(
            player_rect.x + player_rect.width as i32 / 2,
            player_rect.y + player_rect.height as i32 / 2,
        );
        let _ = frame.add_screen_rect(
            RenderLayer::Effects,
            LogicalRect::new(center.x - 18, center.y - 2, 36, 4),
            Rgba::opaque(255, 206, 104),
        );
    }

    // UI is deliberately screen-space and survives either projection mode.
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(0, 0, LOGICAL_VIEWPORT_WIDTH as u32, 3),
        STRIP,
    );
    let health = snapshot.player_health();
    let health_width =
        (48_u32 * u32::from(health.current())).div_euclid(u32::from(health.maximum()).max(1));
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(8, 7, 54, 5),
        Rgba::opaque(19, 22, 29),
    );
    frame.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(11, 9, health_width, 1),
        Rgba::opaque(104, 218, 119),
    );
    add_session_minimap(&mut frame, snapshot, FLOOR_A, DESCENT);
    if let Some(menu) = save_menu {
        add_save_menu_overlay(&mut frame, menu);
    }
    frame.finish(BACKDROP)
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
    fn generated_preview_renders_the_full_dungeon_with_demo_art() {
        let catalog = ValdothPass08Catalog::load_development().expect("catalog loads");
        let preview = ValdothExpeditionPreviewGenerator::default()
            .generate(&catalog, MasterSeed::from_bytes([0x2a; 32]), 1)
            .expect("preview generates");
        assert_eq!(preview.dungeon().tiles().width_tiles(), 80);
        assert_eq!(preview.dungeon().tiles().height_tiles(), 80);
        assert!(preview.dungeon().has_walkable_path());

        let frame = frame_from_generated_expedition(&preview);
        let dungeon_floor_tiles = frame
            .commands()
            .iter()
            .filter(|command| {
                matches!(
                    command,
                    DrawCommand::Tile {
                        art: Some(
                            RuntimeArtFrame::ReferenceDungeonFloorA
                                | RuntimeArtFrame::ReferenceDungeonFloorB
                                | RuntimeArtFrame::ReferenceDungeonFloorC
                                | RuntimeArtFrame::ReferenceDungeonFloorD
                                | RuntimeArtFrame::ReferenceDungeonFloorE
                        ),
                        ..
                    }
                )
            })
            .count();
        let dungeon_wall_tiles = frame
            .commands()
            .iter()
            .filter(|command| {
                matches!(
                    command,
                    DrawCommand::Tile {
                        art: Some(
                            RuntimeArtFrame::ReferenceDungeonWallA
                                | RuntimeArtFrame::ReferenceDungeonWallB
                                | RuntimeArtFrame::ReferenceDungeonWallC
                        ),
                        ..
                    }
                )
            })
            .count();
        assert!(
            dungeon_floor_tiles > 200,
            "full dungeon floor should be visible"
        );
        assert!(
            dungeon_wall_tiles > 4_000,
            "full dungeon wall field should be visible"
        );
        for art in [
            RuntimeArtFrame::ReferenceDoor,
            RuntimeArtFrame::ReferenceDescent,
            RuntimeArtFrame::ReferenceWallTorch,
            RuntimeArtFrame::ReferenceBones,
            RuntimeArtFrame::ReferenceCrackedFloor,
            RuntimeArtFrame::ReferenceFloorMoss,
            RuntimeArtFrame::ReferencePillar,
        ] {
            assert!(
                frame.commands().iter().any(|command| matches!(
                    command,
                    DrawCommand::Sprite { art: Some(candidate), .. } if *candidate == art
                )),
                "generated dungeon should render {art:?}"
            );
        }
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

        let frame = frame_from_generated_expedition_session(session.snapshot(), None);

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
        let ui_count = frame
            .commands()
            .iter()
            .filter(|command| {
                matches!(
                    command,
                    DrawCommand::FillRect {
                        layer: RenderLayer::Ui,
                        ..
                    }
                )
            })
            .count();

        let mut menu = crate::app::save_menu::SaveMenu::new();
        menu.open();
        let frame_with_menu =
            frame_from_generated_expedition_session(session.snapshot(), Some(&menu));
        let menu_ui_count = frame_with_menu
            .commands()
            .iter()
            .filter(|command| {
                matches!(
                    command,
                    DrawCommand::FillRect {
                        layer: RenderLayer::Ui,
                        ..
                    }
                )
            })
            .count();
        assert!(menu_ui_count > ui_count, "menu overlay adds UI rects");

        let after = session.snapshot();
        assert_eq!(after.player(), before_player);
        assert_eq!(after.tick(), before_tick);
    }

    #[test]
    fn isometric_projection_emits_textured_quads_and_keeps_session_read_only() {
        let catalog = ValdothPass08Catalog::load_development().expect("catalog loads");
        let world = ValdothExpeditionPreviewGenerator::default()
            .generate(&catalog, MasterSeed::from_bytes([0x2b; 32]), 1)
            .expect("preview generates")
            .into_runtime_world();
        let session = GeneratedExpeditionSession::new(world).expect("session starts");
        let before = session.snapshot();
        let before_player = before.player();
        let before_tick = before.tick();

        let frame = frame_from_generated_expedition_session_isometric(session.snapshot(), None);

        assert!(frame.commands().iter().any(|command| matches!(
            command,
            DrawCommand::Quad {
                art: Some(
                    RuntimeArtFrame::ReferenceDungeonFloorA
                        | RuntimeArtFrame::ReferenceDungeonFloorB
                        | RuntimeArtFrame::ReferenceDungeonFloorC
                        | RuntimeArtFrame::ReferenceDungeonFloorD
                ),
                ..
            }
        )));
        assert!(frame.commands().iter().any(|command| matches!(
            command,
            DrawCommand::Quad {
                art: Some(
                    RuntimeArtFrame::ReferenceDungeonWallA
                        | RuntimeArtFrame::ReferenceDungeonWallB
                        | RuntimeArtFrame::ReferenceDungeonWallC
                ),
                ..
            }
        )));
        assert!(frame.commands().iter().any(|command| matches!(
            command,
            DrawCommand::Sprite {
                art: Some(
                    RuntimeArtFrame::ReferencePlayerFront
                        | RuntimeArtFrame::ReferencePlayerBack
                        | RuntimeArtFrame::ReferencePlayerSide
                        | RuntimeArtFrame::ReferencePlayerAttack
                ),
                ..
            }
        )));

        let after = session.snapshot();
        assert_eq!(after.player(), before_player);
        assert_eq!(after.tick(), before_tick);
    }
}
