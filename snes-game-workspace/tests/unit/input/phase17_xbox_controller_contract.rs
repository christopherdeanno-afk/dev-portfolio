//! Public controller-path coverage for Pass 17.

use procedural_snes_plus_game::{
    game::LocalGameState,
    input::{SemanticAction, SemanticInput, test_room_bindings},
    platform::input_backend::{
        DeviceControl, DeviceInputEvent, StandardControllerAxis, StandardControllerButton,
    },
};

const CONTROLLER: u32 = 71;

#[test]
fn xbox_style_dpad_and_face_buttons_reach_the_same_semantic_actions_as_keyboard() {
    let mut input = SemanticInput::new(test_room_bindings());
    input.process_device_events([
        pressed_button(StandardControllerButton::DPadRight),
        pressed_button(StandardControllerButton::South),
        pressed_button(StandardControllerButton::East),
    ]);
    let state = input.take_action_state();
    assert!(state.is_held(SemanticAction::MoveRight));
    assert!(state.is_held(SemanticAction::Attack));
    assert!(state.is_held(SemanticAction::Confirm));
    assert!(state.was_pressed(SemanticAction::Attack));
    assert!(state.was_pressed(SemanticAction::Confirm));

    input.process_device_events([released_button(StandardControllerButton::DPadRight)]);
    assert!(!input.take_action_state().is_held(SemanticAction::MoveRight));
}

#[test]
fn left_stick_uses_stable_hysteresis_and_moves_the_deterministic_local_player() {
    let mut input = SemanticInput::new(test_room_bindings());
    let mut game = LocalGameState::new();
    let before = game.snapshot().player().position();
    let left_x = DeviceControl::ControllerAxis {
        controller: CONTROLLER,
        axis: StandardControllerAxis::LeftX,
    };

    input.process_device_events([DeviceInputEvent::AxisValue {
        control: left_x,
        value: 12_001,
    }]);
    let entered = input.take_action_state();
    assert!(entered.is_held(SemanticAction::MoveRight));
    assert!(entered.was_pressed(SemanticAction::MoveRight));
    game.advance(entered).unwrap();
    assert!(game.snapshot().player().position().x_units() > before.x_units());

    input.process_device_events([DeviceInputEvent::AxisValue {
        control: left_x,
        value: 9_000,
    }]);
    assert!(input.take_action_state().is_held(SemanticAction::MoveRight));

    input.process_device_events([DeviceInputEvent::AxisValue {
        control: left_x,
        value: 7_999,
    }]);
    assert!(!input.take_action_state().is_held(SemanticAction::MoveRight));
}

#[test]
fn controller_disconnect_releases_dpad_and_stick_contributions() {
    let mut input = SemanticInput::new(test_room_bindings());
    input.process_device_events([
        pressed_button(StandardControllerButton::DPadUp),
        DeviceInputEvent::AxisValue {
            control: DeviceControl::ControllerAxis {
                controller: CONTROLLER,
                axis: StandardControllerAxis::LeftX,
            },
            value: -14_000,
        },
    ]);
    let held = input.take_action_state();
    assert!(held.is_held(SemanticAction::MoveUp));
    assert!(held.is_held(SemanticAction::MoveLeft));

    input.process_device_events([DeviceInputEvent::ControllerDisconnected {
        controller: CONTROLLER,
    }]);
    let released = input.take_action_state();
    assert!(!released.is_held(SemanticAction::MoveUp));
    assert!(!released.is_held(SemanticAction::MoveLeft));
}

fn pressed_button(button: StandardControllerButton) -> DeviceInputEvent {
    DeviceInputEvent::Pressed(DeviceControl::ControllerButton {
        controller: CONTROLLER,
        button,
    })
}

fn released_button(button: StandardControllerButton) -> DeviceInputEvent {
    DeviceInputEvent::Released(DeviceControl::ControllerButton {
        controller: CONTROLLER,
        button,
    })
}
