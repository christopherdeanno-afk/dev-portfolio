//! Public regression coverage for the bounded Pass 16 local status feedback.

use procedural_snes_plus_game::{
    app::local_game_presentation::frame_from_local_game,
    game::{LocalGameState, LocalSessionPhase},
    input::{ActionState, SemanticAction},
    rendering::{DrawCommand, RenderLayer, Rgba},
};

const HEALTH_FULL: Rgba = Rgba::opaque(220, 82, 86);
const HEALTH_EMPTY: Rgba = Rgba::opaque(76, 49, 57);
const DEFEAT_PANEL: Rgba = Rgba::opaque(72, 25, 40);

#[test]
fn healthy_local_snapshot_gets_one_full_health_pip_per_current_point() {
    let game = LocalGameState::new();
    let frame = frame_from_local_game(&game.snapshot());

    assert_eq!(ui_rect_count_with_color(&frame.commands(), HEALTH_FULL), 4);
    assert_eq!(ui_rect_count_with_color(&frame.commands(), HEALTH_EMPTY), 0);
    assert_eq!(ui_rect_count_with_color(&frame.commands(), DEFEAT_PANEL), 0);
}

#[test]
fn defeated_local_snapshot_exposes_its_existing_phase_to_presentation() {
    let mut game = LocalGameState::new();
    let move_right = ActionState::from_held([SemanticAction::MoveRight]);
    for _ in 0..36 {
        game.advance(move_right).unwrap();
    }
    for _ in 0..120 {
        game.advance(ActionState::default()).unwrap();
    }
    let snapshot = game.snapshot();
    assert_eq!(snapshot.phase(), LocalSessionPhase::Defeated);

    let frame = frame_from_local_game(&snapshot);
    assert_eq!(ui_rect_count_with_color(&frame.commands(), HEALTH_FULL), 0);
    assert_eq!(ui_rect_count_with_color(&frame.commands(), HEALTH_EMPTY), 4);
    assert_eq!(ui_rect_count_with_color(&frame.commands(), DEFEAT_PANEL), 1);
}

fn ui_rect_count_with_color(commands: &[DrawCommand], expected_color: Rgba) -> usize {
    commands
        .iter()
        .filter(|command| {
            matches!(
                command,
                DrawCommand::FillRect {
                    layer: RenderLayer::Ui,
                    color,
                    ..
                } if *color == expected_color
            )
        })
        .count()
}
