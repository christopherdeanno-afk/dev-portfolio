//! Public combat/input boundary coverage for Pass 11.

use procedural_snes_plus_game::{
    game::LocalGameState,
    input::{ActionState, SemanticAction, SemanticInput, test_room_bindings, test_room_scancodes},
    platform::input_backend::{DeviceControl, DeviceInputEvent},
};

fn move_player_to_sentry_range(game: &mut LocalGameState) {
    let move_right = ActionState::from_held([SemanticAction::MoveRight]);
    for _ in 0..30 {
        game.advance(move_right).unwrap();
    }
}

#[test]
fn a_tapped_attack_reaches_one_tick_and_damages_the_fixed_sentry_once() {
    let mut input = SemanticInput::new(test_room_bindings());
    let mut game = LocalGameState::new();
    move_player_to_sentry_range(&mut game);

    input.process_device_events([
        DeviceInputEvent::Pressed(DeviceControl::KeyboardKey(test_room_scancodes::SPACE)),
        DeviceInputEvent::Released(DeviceControl::KeyboardKey(test_room_scancodes::SPACE)),
    ]);
    let attack_tick = input.take_action_state();
    assert!(!attack_tick.is_held(SemanticAction::Attack));
    assert!(attack_tick.was_pressed(SemanticAction::Attack));
    game.advance(attack_tick).unwrap();
    assert_eq!(game.snapshot().enemies()[0].health().current(), 2);

    for _ in 0..20 {
        game.advance(ActionState::default()).unwrap();
    }
    assert_eq!(game.snapshot().enemies()[0].health().current(), 2);
}

#[test]
fn player_contact_damage_uses_simulation_tick_immunity() {
    let mut game = LocalGameState::new();
    let move_right = ActionState::from_held([SemanticAction::MoveRight]);
    for _ in 0..36 {
        game.advance(move_right).unwrap();
    }

    let health_after_contact = game.snapshot().player_health();
    assert_eq!(health_after_contact.current(), 3);
    assert!(health_after_contact.invulnerability_ticks() > 0);
    for _ in 0..5 {
        game.advance(ActionState::default()).unwrap();
    }
    assert_eq!(game.snapshot().player_health().current(), 3);
}
