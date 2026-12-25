//! Headless regression coverage for renderer-neutral local-game presentation.

use procedural_snes_plus_game::{
    app::local_game_presentation::frame_from_local_game,
    game::LocalGameState,
    rendering::{DrawCommand, Rgba},
};

#[test]
fn local_game_snapshot_projects_to_a_repeatable_renderer_neutral_frame() {
    let state = LocalGameState::new();
    let snapshot = state.snapshot();
    let frame = frame_from_local_game(&snapshot);

    assert_eq!(frame, frame_from_local_game(&snapshot));
    assert_eq!(
        frame.commands().first(),
        Some(&DrawCommand::Clear(Rgba::opaque(18, 24, 40)))
    );
    assert!(
        frame
            .commands()
            .iter()
            .any(|command| matches!(command, DrawCommand::Tile { .. }))
    );
}

#[test]
fn presentation_never_mutates_its_local_game_snapshot_source() {
    let state = LocalGameState::new();
    let before = state.snapshot();

    let _ = frame_from_local_game(&before);

    assert_eq!(state.snapshot(), before);
}
