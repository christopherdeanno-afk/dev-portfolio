//! Tile submissions before future atlas/texture resolution.

use crate::rendering::{LogicalRect, Rgba, layers::RenderLayer, runtime_art::RuntimeArtFrame};

/// A single logical tile visual. `color` is a deliberately temporary flat
/// material used by the test room until processed tileset assets are available.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct TileDraw {
    pub layer: RenderLayer,
    pub world_rect: LogicalRect,
    /// Optional processed tile/frame identity.  This stays presentation-only:
    /// world tiles remain semantic Floor/Wall data rather than asset handles.
    pub art: Option<RuntimeArtFrame>,
    pub color: Rgba,
}

impl TileDraw {
    #[must_use]
    pub const fn new(layer: RenderLayer, world_rect: LogicalRect, color: Rgba) -> Self {
        Self {
            layer,
            world_rect,
            art: None,
            color,
        }
    }

    #[must_use]
    pub const fn with_art(
        layer: RenderLayer,
        world_rect: LogicalRect,
        color: Rgba,
        art: RuntimeArtFrame,
    ) -> Self {
        Self {
            layer,
            world_rect,
            art: Some(art),
            color,
        }
    }
}
