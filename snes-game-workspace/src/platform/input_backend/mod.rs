//! Normalized host-device events before the later semantic-action layer.

use std::collections::VecDeque;

#[cfg(feature = "sdl3-platform")]
pub mod sdl3;

/// A host-normalized control identifier; gameplay must not consume this directly.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum DeviceControl {
    KeyboardKey(u16),
    /// A canonical gamepad button supplied by a host mapping layer. These are
    /// positional/controller-standard names, not platform-specific glyphs.
    ControllerButton {
        controller: u32,
        button: StandardControllerButton,
    },
    /// The raw analog value of a supported canonical gamepad axis.
    ControllerAxis {
        controller: u32,
        axis: StandardControllerAxis,
    },
    /// A temporary deterministic digital projection of a supported analog
    /// axis. Only semantic input creates/releases this control.
    ControllerAxisDirection {
        controller: u32,
        axis: StandardControllerAxis,
        direction: AxisDirection,
    },
}

impl DeviceControl {
    /// Wildcard used by the temporary single-local-player profile. It permits
    /// any standardized connected gamepad to contribute controls, but does not
    /// establish player assignment, multiplayer, or persisted device identity.
    pub const ANY_CONTROLLER: u32 = u32::MAX;

    #[must_use]
    pub(crate) const fn controller_id(self) -> Option<u32> {
        match self {
            Self::KeyboardKey(_) => None,
            Self::ControllerButton { controller, .. }
            | Self::ControllerAxis { controller, .. }
            | Self::ControllerAxisDirection { controller, .. } => Some(controller),
        }
    }
}

/// Canonicalized gamepad buttons required by the current Xbox-style local
/// profile. The optional SDL adapter maps its standardized gamepad events here;
/// other host adapters can provide the same values without exposing raw button
/// indices to semantic input or gameplay.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum StandardControllerButton {
    South,
    East,
    Start,
    DPadUp,
    DPadDown,
    DPadLeft,
    DPadRight,
}

/// Canonicalized analog axes currently required by the local-player profile.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum StandardControllerAxis {
    LeftX,
    LeftY,
}

/// Direction of a digital projection of one analog axis.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum AxisDirection {
    Negative,
    Positive,
}

/// An ordered event received from a host input backend.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum DeviceInputEvent {
    Pressed(DeviceControl),
    Released(DeviceControl),
    AxisValue {
        control: DeviceControl,
        value: i16,
    },
    /// Releases every contributing control for a removed gamepad so local
    /// movement/action state cannot remain stuck after unplugging it.
    ControllerDisconnected {
        controller: u32,
    },
}

/// Drains device events in host arrival order for a future semantic-input adapter.
pub trait InputBackend {
    fn drain_events(&mut self) -> Vec<DeviceInputEvent>;
}

/// A dependency-free backend that never reports input.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct NullInput;

impl InputBackend for NullInput {
    fn drain_events(&mut self) -> Vec<DeviceInputEvent> {
        Vec::new()
    }
}

/// A deterministic FIFO used by headless tests and future replay adapters.
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct ScriptedInput {
    events: VecDeque<DeviceInputEvent>,
}

impl ScriptedInput {
    #[must_use]
    pub const fn new() -> Self {
        Self {
            events: VecDeque::new(),
        }
    }

    /// Appends an event in explicit caller-defined order.
    pub fn push(&mut self, event: DeviceInputEvent) {
        self.events.push_back(event);
    }
}

impl InputBackend for ScriptedInput {
    fn drain_events(&mut self) -> Vec<DeviceInputEvent> {
        self.events.drain(..).collect()
    }
}
