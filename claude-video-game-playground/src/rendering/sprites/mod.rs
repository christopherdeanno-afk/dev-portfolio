//! Sprite submissions before future asset-frame/texture resolution.

use crate::rendering::{LogicalRect, Rgba, layers::RenderLayer, runtime_art::RuntimeArtFrame};

/// A single logical sprite visual. `color` is a deliberately temporary flat
/// material used by the test room until a stable asset-frame resolver exists.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct SpriteDraw {
    pub layer: RenderLayer,
    pub world_rect: LogicalRect,
    /// Optional processed frame.  `color` remains the renderer-neutral
    /// fallback for headless/diagnostic adapters and for a failed staged-art
    /// rollout; it is not an asset identity.
    pub art: Option<RuntimeArtFrame>,
    pub color: Rgba,
}

impl SpriteDraw {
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
