//! Public combat-collision boundary coverage for Pass 12.

use procedural_snes_plus_game::{
    game::LocalGameState,
    input::{ActionState, SemanticAction},
};

fn advance_for(game: &mut LocalGameState, actions: ActionState, ticks: usize) {
    for _ in 0..ticks {
        game.advance(actions).unwrap();
    }
}

#[test]
fn living_sentry_is_solid_and_defeat_reopens_its_route() {
    let mut game = LocalGameState::new();
    let move_right = ActionState::from_held([SemanticAction::MoveRight]);
    advance_for(&mut game, move_right, 40);
    let blocked_position = game.snapshot().player().position();
    advance_for(&mut game, move_right, 10);
    assert_eq!(game.snapshot().player().position(), blocked_position);

    for expected_health in [2, 1] {
        game.advance(ActionState::from_pressed([SemanticAction::Attack]))
            .unwrap();
        assert_eq!(
            game.snapshot().enemies()[0].health().current(),
            expected_health
        );
        advance_for(&mut game, ActionState::default(), 12);
    }
    game.advance(ActionState::from_pressed([SemanticAction::Attack]))
        .unwrap();
    assert!(game.snapshot().enemies().is_empty());

    game.advance(move_right).unwrap();
    assert!(
        game.snapshot().player().position().x_units() > blocked_position.x_units(),
        "defeating a solid local fixture must reopen the previously blocked route"
    );
}
