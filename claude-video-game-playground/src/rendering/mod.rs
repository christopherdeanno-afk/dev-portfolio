//! Pure, domain-neutral presentation descriptions.
//!
//! These values are deliberately outside authoritative simulation and save
//! state. A real renderer consumes the command list; headless tests can inspect
//! the same list without SDL, a display, or an audio device. Camera, composition
//! layers, and tile/sprite submissions are project-owned; an SDL adapter only
//! presents the resulting frame.

pub mod camera;
pub mod geometry;
pub mod layers;
pub mod runtime_art;
pub mod sprites;
pub mod tilemap;

pub use camera::Camera;
pub use geometry::{IsometricCamera, LogicalPoint, QuadDraw};
pub use layers::RenderLayer;
pub use runtime_art::RuntimeArtFrame;
pub use sprites::SpriteDraw;
pub use tilemap::TileDraw;

pub const LOGICAL_VIEWPORT_WIDTH: i32 = 320;
pub const LOGICAL_VIEWPORT_HEIGHT: i32 = 180;
pub const LOGICAL_TILE_SIZE: i32 = 16;
/// Temporary generated audio cue retained solely to exercise the host audio
/// path. It is not gameplay audio or an authored asset reference.
pub const LOCAL_LOOP_CONFIRM_CUE_ID: &str = "local_loop.confirm";

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Rgba {
    pub red: u8,
    pub green: u8,
    pub blue: u8,
    pub alpha: u8,
}

impl Rgba {
    #[must_use]
    pub const fn opaque(red: u8, green: u8, blue: u8) -> Self {
        Self {
            red,
            green,
            blue,
            alpha: u8::MAX,
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct LogicalRect {
    pub x: i32,
    pub y: i32,
    pub width: u32,
    pub height: u32,
}

impl LogicalRect {
    #[must_use]
    pub const fn new(x: i32, y: i32, width: u32, height: u32) -> Self {
        Self {
            x,
            y,
            width,
            height,
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum DrawCommand {
    Clear(Rgba),
    /// A screen-space diagnostic/UI rectangle. World visuals should enter via
    /// tile/sprite submissions so the camera and composition order remain
    /// explicit.
    FillRect {
        layer: RenderLayer,
        rect: LogicalRect,
        color: Rgba,
    },
    Tile {
        layer: RenderLayer,
        rect: LogicalRect,
        art: Option<RuntimeArtFrame>,
        color: Rgba,
    },
    Sprite {
        layer: RenderLayer,
        rect: LogicalRect,
        art: Option<RuntimeArtFrame>,
        color: Rgba,
    },
    /// A renderer-neutral textured or flat-color quadrilateral. Points are in
    /// logical screen coordinates and are already projected by presentation;
    /// the SDL adapter only rasterizes the two triangles.
    Quad {
        layer: RenderLayer,
        points: [LogicalPoint; 4],
        art: Option<RuntimeArtFrame>,
        color: Rgba,
    },
}

/// A renderer-neutral presentation frame.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct PresentationFrame {
    commands: Vec<DrawCommand>,
}

impl PresentationFrame {
    #[must_use]
    pub fn commands(&self) -> &[DrawCommand] {
        &self.commands
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
struct PendingCommand {
    layer: RenderLayer,
    depth: i64,
    submission_order: u64,
    command: DrawCommand,
}

/// Builds one stable presentation frame from world-space tile/sprite
/// submissions and explicit screen-space overlays. It owns camera projection,
/// culling, and deterministic composition order while remaining outside all
/// authoritative simulation and saves.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct PresentationFrameBuilder {
    camera: Camera,
    pending: Vec<PendingCommand>,
    next_submission_order: u64,
}

impl PresentationFrameBuilder {
    #[must_use]
    pub fn new(camera: Camera) -> Self {
        Self {
            camera,
            pending: Vec::new(),
            next_submission_order: 0,
        }
    }

    #[must_use]
    pub const fn camera(&self) -> Camera {
        self.camera
    }

    /// Adds a world tile when it intersects the camera viewport. Returns false
    /// when the tile is empty or entirely culled.
    pub fn add_tile(&mut self, tile: TileDraw) -> bool {
        let Some(rect) = self.camera.project(tile.world_rect) else {
            return false;
        };
        self.push(
            tile.layer,
            depth_from_bottom(tile.world_rect),
            DrawCommand::Tile {
                layer: tile.layer,
                rect,
                art: tile.art,
                color: tile.color,
            },
        );
        true
    }

    /// Adds a world sprite when it intersects the camera viewport. Sprite depth
    /// is its logical bottom edge, matching the default bottom-center pivot
    /// convention without making sprite metadata gameplay state.
    pub fn add_sprite(&mut self, sprite: SpriteDraw) -> bool {
        let Some(rect) = self.camera.project(sprite.world_rect) else {
            return false;
        };
        self.push(
            sprite.layer,
            depth_from_bottom(sprite.world_rect),
            DrawCommand::Sprite {
                layer: sprite.layer,
                rect,
                art: sprite.art,
                color: sprite.color,
            },
        );
        true
    }

    /// Adds an already-projected screen-space sprite. This is used by the
    /// isometric presentation path for upright billboards whose world anchor
    /// has already passed through an `IsometricCamera`.
    pub fn add_screen_sprite(&mut self, sprite: SpriteDraw) -> bool {
        if sprite.world_rect.width == 0 || sprite.world_rect.height == 0 {
            return false;
        }
        self.push(
            sprite.layer,
            i64::from(sprite.world_rect.y) + i64::from(sprite.world_rect.height),
            DrawCommand::Sprite {
                layer: sprite.layer,
                rect: sprite.world_rect,
                art: sprite.art,
                color: sprite.color,
            },
        );
        true
    }

    /// Adds an already-projected quadrilateral when its bounds touch the
    /// logical viewport.
    pub fn add_quad(&mut self, quad: QuadDraw) -> bool {
        if !quad.intersects_viewport(self.camera.viewport_size()) {
            return false;
        }
        self.push(
            quad.layer,
            quad.depth,
            DrawCommand::Quad {
                layer: quad.layer,
                points: quad.points,
                art: quad.art,
                color: quad.color,
            },
        );
        true
    }

    /// Adds a camera-independent logical rectangle such as a temporary debug
    /// decoration or a future UI primitive.
    pub fn add_screen_rect(&mut self, layer: RenderLayer, rect: LogicalRect, color: Rgba) {
        if rect.width == 0 || rect.height == 0 {
            return;
        }
        self.push(layer, 0, DrawCommand::FillRect { layer, rect, color });
    }

    #[must_use]
    pub fn finish(mut self, clear: Rgba) -> PresentationFrame {
        self.pending
            .sort_by_key(|entry| (entry.layer.sort_rank(), entry.depth, entry.submission_order));
        let mut commands = Vec::with_capacity(self.pending.len() + 1);
        commands.push(DrawCommand::Clear(clear));
        commands.extend(self.pending.into_iter().map(|entry| entry.command));
        PresentationFrame { commands }
    }

    fn push(&mut self, layer: RenderLayer, depth: i64, command: DrawCommand) {
        self.pending.push(PendingCommand {
            layer,
            depth,
            submission_order: self.next_submission_order,
            command,
        });
        self.next_submission_order = self.next_submission_order.saturating_add(1);
    }
}

fn depth_from_bottom(rect: LogicalRect) -> i64 {
    i64::from(rect.y) + i64::from(rect.height)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn local_game_frame_is_renderer_neutral_and_stable() {
        let state = crate::game::LocalGameState::new();
        let frame = crate::app::local_game_presentation::frame_from_local_game(&state.snapshot());

        assert_eq!(
            frame,
            crate::app::local_game_presentation::frame_from_local_game(&state.snapshot())
        );
        assert_eq!(
            frame.commands().first(),
            Some(&DrawCommand::Clear(Rgba::opaque(18, 24, 40)))
        );
        assert!(frame.commands().len() > 100);
        assert!(
            frame
                .commands()
                .iter()
                .any(|command| matches!(command, DrawCommand::Tile { .. }))
        );
        assert!(
            frame
                .commands()
                .iter()
                .any(|command| matches!(command, DrawCommand::Sprite { .. }))
        );
    }

    #[test]
    fn snapshot_presentation_does_not_change_game_state() {
        let state = crate::game::LocalGameState::new();
        let before = state.snapshot();

        let _ = crate::app::local_game_presentation::frame_from_local_game(&before);

        assert_eq!(state.snapshot(), before);
    }

    #[test]
    fn builder_culls_before_sorting_layers_and_actor_depth() {
        let mut builder = PresentationFrameBuilder::new(Camera::new(100, 50, 32, 20));
        assert!(!builder.add_tile(TileDraw::new(
            RenderLayer::Terrain,
            LogicalRect::new(10, 10, 4, 4),
            Rgba::opaque(1, 2, 3),
        )));
        assert!(builder.add_sprite(SpriteDraw::new(
            RenderLayer::Actors,
            LogicalRect::new(108, 64, 4, 4),
            Rgba::opaque(10, 20, 30),
        )));
        assert!(builder.add_sprite(SpriteDraw::new(
            RenderLayer::Actors,
            LogicalRect::new(104, 54, 4, 4),
            Rgba::opaque(40, 50, 60),
        )));
        builder.add_screen_rect(
            RenderLayer::Ui,
            LogicalRect::new(0, 0, 3, 3),
            Rgba::opaque(70, 80, 90),
        );

        let frame = builder.finish(Rgba::opaque(0, 0, 0));
        assert_eq!(
            frame.commands(),
            [
                DrawCommand::Clear(Rgba::opaque(0, 0, 0)),
                DrawCommand::Sprite {
                    layer: RenderLayer::Actors,
                    rect: LogicalRect::new(4, 4, 4, 4),
                    art: None,
                    color: Rgba::opaque(40, 50, 60),
                },
                DrawCommand::Sprite {
                    layer: RenderLayer::Actors,
                    rect: LogicalRect::new(8, 14, 4, 4),
                    art: None,
                    color: Rgba::opaque(10, 20, 30),
                },
                DrawCommand::FillRect {
                    layer: RenderLayer::Ui,
                    rect: LogicalRect::new(0, 0, 3, 3),
                    color: Rgba::opaque(70, 80, 90),
                },
            ]
        );
    }
}
