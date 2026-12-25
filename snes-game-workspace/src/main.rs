use std::process::ExitCode;

#[cfg(feature = "sdl3-platform")]
fn main() -> ExitCode {
    procedural_snes_plus_game::app::run_player_from_process()
}

#[cfg(not(feature = "sdl3-platform"))]
fn main() -> ExitCode {
    procedural_snes_plus_game::app::run_from_process(
        procedural_snes_plus_game::app::ApplicationMode::Player,
    )
}
