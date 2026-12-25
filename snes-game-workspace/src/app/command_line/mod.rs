//! Minimal deterministic-runner command line parsing.

use std::fmt;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct CommandLineOptions {
    pub ticks: u64,
    pub inject_startup_failure: bool,
}

impl CommandLineOptions {
    pub fn parse<I, S>(arguments: I) -> Result<Self, CommandLineError>
    where
        I: IntoIterator<Item = S>,
        S: AsRef<str>,
    {
        let mut ticks = 0;
        let mut inject_startup_failure = false;
        let mut arguments = arguments.into_iter();

        while let Some(argument) = arguments.next() {
            match argument.as_ref() {
                "--ticks" => {
                    let value = arguments
                        .next()
                        .ok_or(CommandLineError::MissingTicksValue)?;
                    ticks = value
                        .as_ref()
                        .parse()
                        .map_err(|_| CommandLineError::InvalidTicks(value.as_ref().to_owned()))?;
                }
                "--fail-startup" => inject_startup_failure = true,
                "--help" | "-h" => return Err(CommandLineError::HelpRequested),
                value => return Err(CommandLineError::UnknownArgument(value.to_owned())),
            }
        }

        Ok(Self {
            ticks,
            inject_startup_failure,
        })
    }
}

#[derive(Clone, Debug, Eq, PartialEq)]
pub enum CommandLineError {
    MissingTicksValue,
    InvalidTicks(String),
    UnknownArgument(String),
    HelpRequested,
}

impl fmt::Display for CommandLineError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::MissingTicksValue => write!(formatter, "--ticks requires an unsigned integer"),
            Self::InvalidTicks(value) => write!(formatter, "invalid --ticks value: {value}"),
            Self::UnknownArgument(value) => write!(formatter, "unknown argument: {value}"),
            Self::HelpRequested => write!(
                formatter,
                "usage: procedural-snes-plus-headless [--ticks <count>] [--fail-startup]"
            ),
        }
    }
}

impl std::error::Error for CommandLineError {}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_exact_tick_count() {
        assert_eq!(
            CommandLineOptions::parse(["--ticks", "600"]).unwrap(),
            CommandLineOptions {
                ticks: 600,
                inject_startup_failure: false,
            }
        );
    }

    #[test]
    fn rejects_missing_tick_count() {
        assert_eq!(
            CommandLineOptions::parse(["--ticks"]),
            Err(CommandLineError::MissingTicksValue)
        );
    }
}
