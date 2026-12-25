use std::process::ExitCode;

fn main() -> ExitCode {
    procedural_snes_plus_game::app::run_from_process(
        procedural_snes_plus_game::app::ApplicationMode::Headless,
    )
}
