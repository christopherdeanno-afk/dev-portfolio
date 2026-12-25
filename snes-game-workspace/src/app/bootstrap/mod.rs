//! Composition of lifecycle, the headless platform seam, and the runtime core.

use std::fmt;

use crate::app::command_line::CommandLineOptions;
use crate::app::lifecycle::{LifecycleCoordinator, StartupError, StartupRequest};
use crate::platform::headless::HeadlessPlatform;
use crate::replay::state_hashes::{StateHash, hash_authoritative_state};
use crate::runtime::{RuntimeCore, RuntimeError, ShutdownDisposition};

#[derive(Clone, Debug, Eq, PartialEq)]
pub struct HeadlessRunResult {
    pub ticks_executed: u64,
    pub state_hash: StateHash,
    pub shutdown: ShutdownDisposition,
}

#[derive(Debug)]
pub enum BootstrapError {
    Startup(StartupError),
    Runtime(RuntimeError),
}

impl fmt::Display for BootstrapError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Startup(error) => write!(formatter, "startup: {error}"),
            Self::Runtime(error) => write!(formatter, "runtime: {error}"),
        }
    }
}

impl std::error::Error for BootstrapError {}

impl From<StartupError> for BootstrapError {
    fn from(error: StartupError) -> Self {
        Self::Startup(error)
    }
}

impl From<RuntimeError> for BootstrapError {
    fn from(error: RuntimeError) -> Self {
        Self::Runtime(error)
    }
}

pub fn run_headless(options: CommandLineOptions) -> Result<HeadlessRunResult, BootstrapError> {
    // Constructing this marker is the explicit Phase 1 platform seam. It does not
    // open a window, device, socket, or host clock.
    let _platform = HeadlessPlatform::new();
    let mut lifecycle = LifecycleCoordinator::new();
    lifecycle.initialize(StartupRequest {
        inject_failure: options.inject_startup_failure,
    })?;

    let mut runtime = RuntimeCore::new();
    runtime.run_exact_ticks(options.ticks)?;
    let state_hash = hash_authoritative_state(runtime.authoritative_state());
    let shutdown = lifecycle.shutdown(&mut runtime);

    debug_assert_eq!(shutdown, ShutdownDisposition::Clean);
    Ok(HeadlessRunResult {
        ticks_executed: options.ticks,
        state_hash,
        shutdown,
    })
}
