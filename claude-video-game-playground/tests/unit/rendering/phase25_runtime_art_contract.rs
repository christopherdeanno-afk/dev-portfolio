use std::{path::PathBuf, process::Command};

use procedural_snes_plus_game::{
    app::{
        generated_expedition_presentation::frame_from_generated_expedition_session,
        local_game_presentation::frame_from_local_game,
    },
    game::{LocalGameState, expedition_session::GeneratedExpeditionSession},
    generation::{
        master_seed::MasterSeed,
        overworld::{ValdothExpeditionPreviewGenerator, ValdothPass08Catalog},
    },
    rendering::{DrawCommand, RuntimeArtFrame},
};

#[test]
fn processed_bmp_frames_have_a_verified_source_to_runtime_contract() {
    let project_root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let report = Command::new("python3")
        .arg(project_root.join("tools/asset_pipeline/src/build_valdoth_kenney_starter_art.py"))
        .current_dir(&project_root)
        .output()
        .expect("Python 3 launches the runtime-art verification tool");
    assert!(
        report.status.success(),
        "{}",
        String::from_utf8_lossy(&report.stderr)
    );
    assert!(
        String::from_utf8_lossy(&report.stdout)
            .contains("verified 5 Kenney starter source assets and 5 runtime frames")
    );
}

#[test]
fn local_fixture_uses_stable_processed_art_without_making_art_game_state() {
    let game = LocalGameState::new();
    let before = game.snapshot();
    let frame = frame_from_local_game(&before);

    let frames = command_art(&frame);
    assert!(frames.contains(&RuntimeArtFrame::DungeonFloor));
    assert!(frames.contains(&RuntimeArtFrame::DungeonWall));
    assert!(frames.contains(&RuntimeArtFrame::PlayerAdventurer));
    assert!(frames.contains(&RuntimeArtFrame::EncounterMarker));
    assert_eq!(game.snapshot(), before);
}

#[test]
fn generated_overworld_projection_requests_the_bound_starter_frames() {
    let catalog = ValdothPass08Catalog::load_development().expect("catalog loads");
    let world = ValdothExpeditionPreviewGenerator::default()
        .generate(&catalog, MasterSeed::from_bytes([0x25; 32]), 1)
        .expect("preview generates")
        .into_runtime_world();
    let session = GeneratedExpeditionSession::new(world).expect("session starts");
    let before = session.snapshot();
    let frame = frame_from_generated_expedition_session(before, None);

    let frames = command_art(&frame);
    assert!(frames.contains(&RuntimeArtFrame::OverworldGrass));
    assert!(frames.contains(&RuntimeArtFrame::PlayerAdventurer));
    assert_eq!(session.snapshot().tick(), 0);
}

#[test]
fn runtime_frame_locations_are_stable_and_staging_relative() {
    for frame in RuntimeArtFrame::ALL {
        assert!(frame.stable_id().starts_with("asset.valdoth.frame."));
        assert!(
            frame
                .bundle_relative_path()
                .starts_with("assets/processed/")
        );
        assert_eq!(frame.logical_width_pixels(), 16);
        assert_eq!(frame.logical_height_pixels(), 16);
    }
}

fn command_art(
    frame: &procedural_snes_plus_game::rendering::PresentationFrame,
) -> Vec<RuntimeArtFrame> {
    frame
        .commands()
        .iter()
        .filter_map(|command| match command {
            DrawCommand::Tile { art, .. }
            | DrawCommand::Sprite { art, .. }
            | DrawCommand::Quad { art, .. } => *art,
            DrawCommand::Clear(_) | DrawCommand::FillRect { .. } => None,
        })
        .collect()
}
