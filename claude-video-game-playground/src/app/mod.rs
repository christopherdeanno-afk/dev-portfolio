//! Executable composition for headless runtime and optional local gameplay.

pub mod bootstrap;
pub mod command_line;
pub mod generated_expedition_presentation;
#[cfg(feature = "sdl3-platform")]
pub mod graphical_test_room;
pub mod lifecycle;
pub mod local_game_presentation;
pub mod save_menu;

use std::fmt;
use std::process::ExitCode;

use bootstrap::{BootstrapError, HeadlessRunResult};
use command_line::{CommandLineError, CommandLineOptions};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ApplicationMode {
    /// The ordinary player entry point. Without the optional SDL3 feature it
    /// retains the headless-compatible baseline; with that feature `main` enters
    /// the bounded graphical local gameplay loop instead.
    Player,
    /// The display-free deterministic executable used by tests and tools.
    Headless,
}

impl ApplicationMode {
    fn label(self) -> &'static str {
        match self {
            Self::Player => "player",
            Self::Headless => "headless",
        }
    }
}

#[derive(Debug)]
pub enum ApplicationError {
    CommandLine(CommandLineError),
    Bootstrap(BootstrapError),
}

impl ApplicationError {
    pub fn exit_code(&self) -> u8 {
        match self {
            Self::CommandLine(_) => 2,
            Self::Bootstrap(BootstrapError::Startup(_)) => 70,
            Self::Bootstrap(BootstrapError::Runtime(_)) => 1,
        }
    }
}

impl fmt::Display for ApplicationError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::CommandLine(error) => write!(formatter, "command-line error: {error}"),
            Self::Bootstrap(error) => write!(formatter, "application bootstrap failed: {error}"),
        }
    }
}

impl std::error::Error for ApplicationError {}

impl From<CommandLineError> for ApplicationError {
    fn from(error: CommandLineError) -> Self {
        Self::CommandLine(error)
    }
}

impl From<BootstrapError> for ApplicationError {
    fn from(error: BootstrapError) -> Self {
        Self::Bootstrap(error)
    }
}

pub fn run_with_arguments<I, S>(arguments: I) -> Result<HeadlessRunResult, ApplicationError>
where
    I: IntoIterator<Item = S>,
    S: AsRef<str>,
{
    let options = CommandLineOptions::parse(arguments)?;
    Ok(bootstrap::run_headless(options)?)
}

pub fn run_from_process(mode: ApplicationMode) -> ExitCode {
    match run_with_arguments(std::env::args().skip(1)) {
        Ok(result) => {
            println!("mode={}", mode.label());
            println!("ticks={}", result.ticks_executed);
            println!("state_hash_schema={}", result.state_hash.schema_version());
            println!("state_hash={}", result.state_hash);
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("{error}");
            ExitCode::from(error.exit_code())
        }
    }
}

/// Runs the SDL3-hosted deterministic local gameplay loop when the optional
/// platform feature is enabled. SDL owns only device/presentation work; this
/// application composition owns semantic actions, ticks, and local game state.
#[cfg(feature = "sdl3-platform")]
pub fn run_player_from_process() -> ExitCode {
    match graphical_test_room::run_from_process(std::env::args().skip(1)) {
        Ok(result) => {
            println!("mode={}", result.mode.label());
            println!("frames_presented={}", result.frames_presented);
            println!("ticks_executed={}", result.ticks_executed);
            println!("closed_by_user={}", result.closed_by_user);
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("graphical test-room failed: {error}");
            ExitCode::from(error.exit_code())
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn identical_headless_runs_produce_identical_results() {
        let first = run_with_arguments(["--ticks", "600"]).expect("first run succeeds");
        let second = run_with_arguments(["--ticks", "600"]).expect("second run succeeds");

        assert_eq!(first, second);
        assert_eq!(first.ticks_executed, 600);
    }

    #[test]
    fn startup_failure_has_an_explicit_failure_exit_code() {
        let error = run_with_arguments(["--fail-startup"])
            .expect_err("injected startup failure must not produce a session");

        assert_eq!(error.exit_code(), 70);
    }
}
