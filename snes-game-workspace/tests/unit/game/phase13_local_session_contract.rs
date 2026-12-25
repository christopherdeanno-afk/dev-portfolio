//! Public local-session lifecycle coverage for Pass 13.

use procedural_snes_plus_game::{
    game::{LocalGameState, LocalSessionPhase},
    input::{ActionState, SemanticAction},
};

#[test]
fn defeat_requires_a_confirm_press_to_reset_only_the_local_fixture() {
    let mut game = LocalGameState::new();
    let initial_player_position = game.snapshot().player().position();
    let move_right = ActionState::from_held([SemanticAction::MoveRight]);
    for _ in 0..36 {
        game.advance(move_right).unwrap();
    }
    for _ in 0..120 {
        game.advance(ActionState::default()).unwrap();
    }
    let defeated = game.snapshot();
    assert_eq!(defeated.phase(), LocalSessionPhase::Defeated);

    game.advance(ActionState::from_held_and_pressed(
        [SemanticAction::MoveRight],
        [SemanticAction::Attack],
    ))
    .unwrap();
    let frozen = game.snapshot();
    assert_eq!(frozen.phase(), defeated.phase());
    assert_eq!(frozen.player(), defeated.player());
    assert_eq!(frozen.player_health(), defeated.player_health());
    assert_eq!(frozen.player_is_attacking(), defeated.player_is_attacking());
    assert_eq!(frozen.enemies(), defeated.enemies());
    assert_eq!(frozen.world(), defeated.world());
    assert_eq!(frozen.tick(), defeated.tick() + 1);

    game.advance(ActionState::from_held([SemanticAction::Confirm]))
        .unwrap();
    assert_eq!(game.snapshot().phase(), LocalSessionPhase::Defeated);

    game.advance(ActionState::from_pressed([SemanticAction::Confirm]))
        .unwrap();
    let restarted = game.snapshot();
    assert_eq!(restarted.phase(), LocalSessionPhase::Playing);
    assert_eq!(restarted.player().position(), initial_player_position);
    assert_eq!(restarted.player_health().current(), 4);
    assert_eq!(restarted.enemies().len(), 1);
}
