//! Public local-actor lifecycle coverage for Pass 14.

use procedural_snes_plus_game::{
    game::{LocalGameState, LocalSessionPhase},
    input::{ActionState, SemanticAction},
};

#[test]
fn a_fixture_restart_replaces_the_active_actor_without_reusing_its_identity() {
    let mut game = LocalGameState::new();
    let initial = game.snapshot();
    assert_eq!(initial.enemies().len(), 1);
    let initial_sentry_id = initial.enemies()[0].id();

    let move_right = ActionState::from_held([SemanticAction::MoveRight]);
    for _ in 0..36 {
        game.advance(move_right).unwrap();
    }
    for _ in 0..120 {
        game.advance(ActionState::default()).unwrap();
    }
    assert_eq!(game.snapshot().phase(), LocalSessionPhase::Defeated);

    game.advance(ActionState::from_pressed([SemanticAction::Confirm]))
        .unwrap();
    let restarted = game.snapshot();
    assert_eq!(restarted.phase(), LocalSessionPhase::Playing);
    assert_eq!(restarted.enemies().len(), 1);
    assert!(restarted.enemies()[0].id() > initial_sentry_id);
}
