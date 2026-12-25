//! Renderer-neutral geometric submissions for the custom Valdoth 2.5D path.
//!
//! The game does not need a general-purpose engine to get depth.  A dungeon
//! tile can be submitted as a textured quadrilateral, while actors and props
//! remain upright billboard sprites.  SDL is only responsible for rasterizing
//! these commands; projection, ordering, and the scene vocabulary stay in the
//! Rust presentation layer.

use crate::rendering::{LogicalRect, Rgba, RuntimeArtFrame, layers::RenderLayer};

/// A logical-pixel point in the final viewport.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct LogicalPoint {
    pub x: i32,
    pub y: i32,
}

impl LogicalPoint {
    #[must_use]
    pub const fn new(x: i32, y: i32) -> Self {
        Self { x, y }
    }

    #[must_use]
    pub const fn offset(self, x: i32, y: i32) -> Self {
        Self {
            x: self.x.saturating_add(x),
            y: self.y.saturating_add(y),
        }
    }
}

/// One already-projected textured or flat-color quadrilateral.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct QuadDraw {
    pub layer: RenderLayer,
    pub points: [LogicalPoint; 4],
    pub depth: i64,
    pub art: Option<RuntimeArtFrame>,
    pub color: Rgba,
}

impl QuadDraw {
    #[must_use]
    pub const fn with_art(
        layer: RenderLayer,
        points: [LogicalPoint; 4],
        depth: i64,
        color: Rgba,
        art: RuntimeArtFrame,
    ) -> Self {
        Self {
            layer,
            points,
            depth,
            art: Some(art),
            color,
        }
    }

    #[must_use]
    pub const fn solid(
        layer: RenderLayer,
        points: [LogicalPoint; 4],
        depth: i64,
        color: Rgba,
    ) -> Self {
        Self {
            layer,
            points,
            depth,
            art: None,
            color,
        }
    }

    #[must_use]
    pub fn intersects_viewport(self, viewport: (u32, u32)) -> bool {
        let (width, height) = (i64::from(viewport.0), i64::from(viewport.1));
        let min_x = self.points.iter().map(|point| i64::from(point.x)).min();
        let max_x = self.points.iter().map(|point| i64::from(point.x)).max();
        let min_y = self.points.iter().map(|point| i64::from(point.y)).min();
        let max_y = self.points.iter().map(|point| i64::from(point.y)).max();
        let (Some(min_x), Some(max_x), Some(min_y), Some(max_y)) = (min_x, max_x, min_y, max_y)
        else {
            return false;
        };
        max_x > 0 && max_y > 0 && min_x < width && min_y < height
    }
}

/// A fixed-pixel orthographic isometric camera.  It projects the authoritative
/// grid into a diamond floor plane and gives sprites a screen-space billboard
/// anchor.  It is presentation-only; the simulation still uses square tiles.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct IsometricCamera {
    focus_x: i32,
    focus_y: i32,
    viewport_width: u32,
    viewport_height: u32,
    half_tile_width: i32,
    half_tile_height: i32,
    tile_size: i32,
}

impl IsometricCamera {
    #[must_use]
    pub const fn new(
        focus_x: i32,
        focus_y: i32,
        viewport_width: u32,
        viewport_height: u32,
    ) -> Self {
        Self {
            focus_x,
            focus_y,
            viewport_width,
            viewport_height,
            // A 16px source tile becomes a 16×8 diamond.  Keeping these as
            // integer values preserves crisp pixel-art edges at the logical
            // 320×180 viewport and its nearest-neighbour window scale.
            half_tile_width: 8,
            half_tile_height: 4,
            tile_size: 16,
        }
    }

    #[must_use]
    pub const fn viewport_size(self) -> (u32, u32) {
        (self.viewport_width, self.viewport_height)
    }

    /// Projects a world pixel point.  World coordinates remain square-grid
    /// pixels; only this presentation mapping sees the isometric transform.
    #[must_use]
    pub fn project_world(self, world_x: i32, world_y: i32) -> LogicalPoint {
        let focus_u = i64::from(self.focus_x) - i64::from(self.focus_y);
        let focus_v = i64::from(self.focus_x) + i64::from(self.focus_y);
        let world_u = i64::from(world_x) - i64::from(world_y);
        let world_v = i64::from(world_x) + i64::from(world_y);
        let center_x = i64::from(self.viewport_width / 2);
        let center_y = i64::from(self.viewport_height / 2);
        let screen_x = center_x.saturating_add(
            (world_u - focus_u) * i64::from(self.half_tile_width) / i64::from(self.tile_size),
        );
        let screen_y = center_y.saturating_add(
            (world_v - focus_v) * i64::from(self.half_tile_height) / i64::from(self.tile_size),
        );
        LogicalPoint::new(
            screen_x.clamp(i64::from(i32::MIN), i64::from(i32::MAX)) as i32,
            screen_y.clamp(i64::from(i32::MIN), i64::from(i32::MAX)) as i32,
        )
    }

    /// Returns the four corners of a floor tile in clockwise screen order.
    #[must_use]
    pub fn project_floor_tile(self, tile_x: i32, tile_y: i32) -> [LogicalPoint; 4] {
        let world_x = tile_x.saturating_mul(self.tile_size);
        let world_y = tile_y.saturating_mul(self.tile_size);
        [
            self.project_world(world_x, world_y),
            self.project_world(world_x.saturating_add(self.tile_size), world_y),
            self.project_world(
                world_x.saturating_add(self.tile_size),
                world_y.saturating_add(self.tile_size),
            ),
            self.project_world(world_x, world_y.saturating_add(self.tile_size)),
        ]
    }

    /// Projects an upright sprite anchored at a world pixel base point.
    #[must_use]
    pub fn project_billboard(
        self,
        world_x: i32,
        world_y: i32,
        width: u32,
        height: u32,
    ) -> LogicalRect {
        let base = self.project_world(world_x, world_y);
        LogicalRect::new(
            base.x
                .saturating_sub((width / 2).min(i32::MAX as u32) as i32),
            base.y.saturating_sub(height.min(i32::MAX as u32) as i32),
            width,
            height,
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn floor_tile_projects_to_a_diamond_around_the_camera_focus() {
        let camera = IsometricCamera::new(16, 16, 320, 180);
        assert_eq!(
            camera.project_floor_tile(1, 1),
            [
                LogicalPoint::new(160, 90),
                LogicalPoint::new(168, 94),
                LogicalPoint::new(160, 98),
                LogicalPoint::new(152, 94),
            ]
        );
    }

    #[test]
    fn billboard_anchors_at_the_projected_world_base() {
        let camera = IsometricCamera::new(16, 16, 320, 180);
        assert_eq!(
            camera.project_billboard(24, 32, 24, 24),
            LogicalRect::new(144, 72, 24, 24)
        );
    }

    #[test]
    fn offscreen_quads_are_cullable_without_a_renderer() {
        let quad = QuadDraw::solid(
            RenderLayer::Terrain,
            [
                LogicalPoint::new(-20, 10),
                LogicalPoint::new(-1, 10),
                LogicalPoint::new(-1, 20),
                LogicalPoint::new(-20, 20),
            ],
            0,
            Rgba::opaque(1, 2, 3),
        );
        assert!(!quad.intersects_viewport((320, 180)));
    }
}
