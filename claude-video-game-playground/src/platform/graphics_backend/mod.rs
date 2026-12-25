//! Renderer adapters for pure presentation command lists.
//!
//! The SDL3 host is feature-gated so headless verification has no SDL linkage
//! or device requirement.

#[cfg(feature = "sdl3-platform")]
mod sdl3_test_room;

#[cfg(feature = "sdl3-platform")]
pub use sdl3_test_room::{HostFrameInput, Sdl3GraphicsHost, Sdl3GraphicsHostError};
