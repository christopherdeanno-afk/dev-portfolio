//! Presentation-only world-to-view projection and clipping.

use crate::rendering::LogicalRect;

/// A logical-pixel viewport positioned in presentation world coordinates.
/// It never feeds back into authoritative simulation.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Camera {
    world_x: i32,
    world_y: i32,
    viewport_width: u32,
    viewport_height: u32,
}

impl Camera {
    #[must_use]
    pub const fn new(
        world_x: i32,
        world_y: i32,
        viewport_width: u32,
        viewport_height: u32,
    ) -> Self {
        Self {
            world_x,
            world_y,
            viewport_width,
            viewport_height,
        }
    }

    #[must_use]
    pub const fn world_origin(&self) -> (i32, i32) {
        (self.world_x, self.world_y)
    }

    #[must_use]
    pub const fn viewport_size(&self) -> (u32, u32) {
        (self.viewport_width, self.viewport_height)
    }

    /// Projects a world rectangle into camera-local logical pixels, clipping it
    /// to the viewport. Empty/offscreen rectangles are not submitted.
    #[must_use]
    pub fn project(&self, world_rect: LogicalRect) -> Option<LogicalRect> {
        if world_rect.width == 0 || world_rect.height == 0 {
            return None;
        }

        let viewport_right = i64::from(self.viewport_width.min(i32::MAX as u32));
        let viewport_bottom = i64::from(self.viewport_height.min(i32::MAX as u32));
        if viewport_right == 0 || viewport_bottom == 0 {
            return None;
        }

        let left = i64::from(world_rect.x) - i64::from(self.world_x);
        let top = i64::from(world_rect.y) - i64::from(self.world_y);
        let right = left + i64::from(world_rect.width);
        let bottom = top + i64::from(world_rect.height);
        let clipped_left = left.clamp(0, viewport_right);
        let clipped_top = top.clamp(0, viewport_bottom);
        let clipped_right = right.clamp(0, viewport_right);
        let clipped_bottom = bottom.clamp(0, viewport_bottom);
        if clipped_left >= clipped_right || clipped_top >= clipped_bottom {
            return None;
        }

        Some(LogicalRect::new(
            clipped_left as i32,
            clipped_top as i32,
            (clipped_right - clipped_left) as u32,
            (clipped_bottom - clipped_top) as u32,
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn projects_and_clips_world_rectangles_without_changing_world_coordinates() {
        let camera = Camera::new(100, 50, 32, 20);

        assert_eq!(
            camera.project(LogicalRect::new(96, 56, 10, 8)),
            Some(LogicalRect::new(0, 6, 6, 8))
        );
        assert_eq!(camera.project(LogicalRect::new(132, 50, 1, 1)), None);
        assert_eq!(camera.world_origin(), (100, 50));
    }
}
