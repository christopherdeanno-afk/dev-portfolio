//! Public local-loop boundary coverage for Pass 10.

use procedural_snes_plus_game::{
    app::local_game_presentation::frame_from_local_game,
    game::LocalGameState,
    input::{SemanticInput, test_room_bindings, test_room_scancodes},
    platform::input_backend::{DeviceControl, DeviceInputEvent},
};

#[test]
fn device_events_become_semantic_held_state_before_the_deterministic_player_tick() {
    let mut input = SemanticInput::new(test_room_bindings());
    let mut game = LocalGameState::new();
    let initial = game.snapshot().player().position();

    input.process_device_events([DeviceInputEvent::Pressed(DeviceControl::KeyboardKey(
        test_room_scancodes::D,
    ))]);
    game.advance(input.take_action_state()).unwrap();
    let after_press = game.snapshot().player().position();
    assert!(after_press.x_units() > initial.x_units());

    input.process_device_events([DeviceInputEvent::Released(DeviceControl::KeyboardKey(
        test_room_scancodes::D,
    ))]);
    game.advance(input.take_action_state()).unwrap();
    assert_eq!(game.snapshot().player().position(), after_press);
}

#[test]
fn snapshot_rendering_is_stable_and_never_part_of_local_game_mutation() {
    let game = LocalGameState::new();
    let snapshot = game.snapshot();

    assert_eq!(
        frame_from_local_game(&snapshot),
        frame_from_local_game(&snapshot)
    );
    assert_eq!(game.snapshot(), snapshot);
}
