//! Controller-profile boundary for the current local-player fixture.
//!
//! Canonical buttons and axes arrive from a platform adapter, semantic input
//! owns deadzone/hysteresis and binding translation, and gameplay receives only
//! device-free actions. This module intentionally owns no SDL types, player
//! assignment, rumble, persisted remapping, Steam Input, or glyph art.

pub use crate::input::bindings::{CONTROLLER_AXIS_ENTER_THRESHOLD, CONTROLLER_AXIS_EXIT_THRESHOLD};
pub use crate::platform::input_backend::{
    AxisDirection, StandardControllerAxis, StandardControllerButton,
};
