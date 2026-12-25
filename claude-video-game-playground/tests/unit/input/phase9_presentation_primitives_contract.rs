//! Public contract coverage for the Pass 9 presentation/input primitives.

use procedural_snes_plus_game::{
    game::LocalGameState,
    input::{ActionEdge, SemanticAction, SemanticInput, test_room_bindings, test_room_scancodes},
    platform::input_backend::{DeviceControl, DeviceInputEvent},
    rendering::{
        Camera, DrawCommand, LogicalRect, PresentationFrameBuilder, RenderLayer, Rgba, SpriteDraw,
        TileDraw,
    },
};

#[test]
fn normalized_device_events_cross_the_semantic_boundary_before_a_local_tick_consumes_held_state() {
    let mut input = SemanticInput::new(test_room_bindings());
    let mut game = LocalGameState::new();
    let initial_position = game.snapshot().player().position();

    let actions = input.process_device_events([
        DeviceInputEvent::Pressed(DeviceControl::KeyboardKey(test_room_scancodes::W)),
        DeviceInputEvent::Pressed(DeviceControl::KeyboardKey(test_room_scancodes::RETURN)),
    ]);

    assert_eq!(
        actions,
        [
            ActionEdge::Pressed(SemanticAction::MoveUp),
            ActionEdge::Pressed(SemanticAction::Confirm),
        ]
    );
    game.advance(input.take_action_state()).unwrap();
    let after = game.snapshot().player().position();
    assert_eq!(after.x_units(), initial_position.x_units());
    assert!(after.y_units() < initial_position.y_units());
}

#[test]
fn pure_frame_builder_projects_culls_and_orders_world_visuals_before_ui() {
    let mut builder = PresentationFrameBuilder::new(Camera::new(32, 16, 32, 32));
    assert!(!builder.add_tile(TileDraw::new(
        RenderLayer::Terrain,
        LogicalRect::new(0, 0, 8, 8),
        Rgba::opaque(1, 2, 3),
    )));
    assert!(builder.add_sprite(SpriteDraw::new(
        RenderLayer::Actors,
        LogicalRect::new(36, 20, 8, 8),
        Rgba::opaque(4, 5, 6),
    )));
    builder.add_screen_rect(
        RenderLayer::Ui,
        LogicalRect::new(1, 2, 3, 4),
        Rgba::opaque(7, 8, 9),
    );

    let frame = builder.finish(Rgba::opaque(0, 0, 0));
    assert_eq!(
        frame.commands(),
        [
            DrawCommand::Clear(Rgba::opaque(0, 0, 0)),
            DrawCommand::Sprite {
                layer: RenderLayer::Actors,
                rect: LogicalRect::new(4, 4, 8, 8),
                art: None,
                color: Rgba::opaque(4, 5, 6),
            },
            DrawCommand::FillRect {
                layer: RenderLayer::Ui,
                rect: LogicalRect::new(1, 2, 3, 4),
                color: Rgba::opaque(7, 8, 9),
            },
        ]
    );
}
