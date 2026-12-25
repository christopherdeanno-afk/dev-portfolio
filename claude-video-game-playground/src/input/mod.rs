//! Device-independent input actions and bindings.
//!
//! SDL and other host backends normalize physical controls in `platform`; this
//! module maps those controls into semantic actions without mutating gameplay,
//! simulation, or persistent state.

pub mod actions;
pub mod bindings;
pub mod controller;

pub use actions::{ActionEdge, ActionState, SemanticAction};
pub use bindings::{InputBinding, InputBindings, SemanticInput};

/// Temporary physical identifiers used only by the bounded local gameplay loop.
/// They live beside the temporary binding profile, not in rendering or SDL code.
pub mod test_room_scancodes {
    pub const A: u16 = 4;
    pub const D: u16 = 7;
    pub const S: u16 = 22;
    pub const W: u16 = 26;
    pub const SPACE: u16 = 44;
    pub const Q: u16 = 20;
    pub const RETURN: u16 = 40;
    pub const ESCAPE: u16 = 41;
    pub const BACKSPACE: u16 = 42;
}

/// Standardized controller controls for the temporary single-local-player
/// profile. SDL maps Xbox-style pads into equivalent south/east/D-pad/left-stick
/// controls; this module deliberately contains no SDL values or glyph assets.
pub mod test_room_controller {
    use crate::platform::input_backend::{AxisDirection, StandardControllerAxis};

    pub const MOVE_LEFT: (StandardControllerAxis, AxisDirection) =
        (StandardControllerAxis::LeftX, AxisDirection::Negative);
    pub const MOVE_RIGHT: (StandardControllerAxis, AxisDirection) =
        (StandardControllerAxis::LeftX, AxisDirection::Positive);
    pub const MOVE_UP: (StandardControllerAxis, AxisDirection) =
        (StandardControllerAxis::LeftY, AxisDirection::Negative);
    pub const MOVE_DOWN: (StandardControllerAxis, AxisDirection) =
        (StandardControllerAxis::LeftY, AxisDirection::Positive);
}

/// The temporary local-loop profile proves the semantic layer without declaring
/// a final player-control scheme or persistent settings format. `Space` is the
/// bounded melee-action fixture, `Q` uses explicitly consumable rewards, and
/// `Return` remains the temporary confirm action used by the generated host
/// tone.
#[must_use]
pub fn test_room_bindings() -> InputBindings {
    use crate::platform::input_backend::{
        AxisDirection, DeviceControl, StandardControllerAxis, StandardControllerButton,
    };

    let any_controller = DeviceControl::ANY_CONTROLLER;
    InputBindings::new([
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::W),
            SemanticAction::MoveUp,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::S),
            SemanticAction::MoveDown,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::A),
            SemanticAction::MoveLeft,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::D),
            SemanticAction::MoveRight,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::SPACE),
            SemanticAction::Attack,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::Q),
            SemanticAction::UseItem,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::RETURN),
            SemanticAction::Confirm,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::ESCAPE),
            SemanticAction::Pause,
        ),
        InputBinding::new(
            DeviceControl::KeyboardKey(test_room_scancodes::BACKSPACE),
            SemanticAction::Cancel,
        ),
        InputBinding::new(
            DeviceControl::ControllerButton {
                controller: any_controller,
                button: StandardControllerButton::DPadUp,
            },
            SemanticAction::MoveUp,
        ),
        InputBinding::new(
            DeviceControl::ControllerButton {
                controller: any_controller,
                button: StandardControllerButton::DPadDown,
            },
            SemanticAction::MoveDown,
        ),
        InputBinding::new(
            DeviceControl::ControllerButton {
                controller: any_controller,
                button: StandardControllerButton::DPadLeft,
            },
            SemanticAction::MoveLeft,
        ),
        InputBinding::new(
            DeviceControl::ControllerButton {
                controller: any_controller,
                button: StandardControllerButton::DPadRight,
            },
            SemanticAction::MoveRight,
        ),
        InputBinding::new(
            DeviceControl::ControllerAxisDirection {
                controller: any_controller,
                axis: StandardControllerAxis::LeftX,
                direction: AxisDirection::Negative,
            },
            SemanticAction::MoveLeft,
        ),
        InputBinding::new(
            DeviceControl::ControllerAxisDirection {
                controller: any_controller,
                axis: StandardControllerAxis::LeftX,
                direction: AxisDirection::Positive,
            },
            SemanticAction::MoveRight,
        ),
        InputBinding::new(
            DeviceControl::ControllerAxisDirection {
                controller: any_controller,
                axis: StandardControllerAxis::LeftY,
                direction: AxisDirection::Negative,
            },
            SemanticAction::MoveUp,
        ),
        InputBinding::new(
            DeviceControl::ControllerAxisDirection {
                controller: any_controller,
                axis: StandardControllerAxis::LeftY,
                direction: AxisDirection::Positive,
            },
            SemanticAction::MoveDown,
        ),
        InputBinding::new(
            DeviceControl::ControllerButton {
                controller: any_controller,
                button: StandardControllerButton::South,
            },
            SemanticAction::Attack,
        ),
        InputBinding::new(
            DeviceControl::ControllerButton {
                controller: any_controller,
                button: StandardControllerButton::East,
            },
            SemanticAction::Confirm,
        ),
        InputBinding::new(
            DeviceControl::ControllerButton {
                controller: any_controller,
                button: StandardControllerButton::Start,
            },
            SemanticAction::Pause,
        ),
    ])
}
