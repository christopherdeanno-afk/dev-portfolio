//! Ordered process lifecycle for the first native runtime pass.

use std::fmt;

use crate::runtime::{RuntimeCore, ShutdownDisposition};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum LifecyclePhase {
    New,
    Initializing,
    Running,
    Quiescing,
    Shutdown,
    Failed,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct StartupRequest {
    pub inject_failure: bool,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum StartupError {
    InjectedFailure,
    InvalidPhase(LifecyclePhase),
}

impl fmt::Display for StartupError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InjectedFailure => write!(formatter, "startup failure was explicitly requested"),
            Self::InvalidPhase(phase) => write!(formatter, "cannot initialize from {phase:?}"),
        }
    }
}

impl std::error::Error for StartupError {}

#[derive(Debug)]
pub struct LifecycleCoordinator {
    phase: LifecyclePhase,
}

impl LifecycleCoordinator {
    pub fn new() -> Self {
        Self {
            phase: LifecyclePhase::New,
        }
    }

    pub fn phase(&self) -> LifecyclePhase {
        self.phase
    }

    pub fn initialize(&mut self, request: StartupRequest) -> Result<(), StartupError> {
        if self.phase != LifecyclePhase::New {
            return Err(StartupError::InvalidPhase(self.phase));
        }

        self.phase = LifecyclePhase::Initializing;
        if request.inject_failure {
            self.phase = LifecyclePhase::Failed;
            return Err(StartupError::InjectedFailure);
        }

        self.phase = LifecyclePhase::Running;
        Ok(())
    }

    pub fn shutdown(&mut self, runtime: &mut RuntimeCore) -> ShutdownDisposition {
        match self.phase {
            LifecyclePhase::Shutdown => ShutdownDisposition::Clean,
            LifecyclePhase::Running => {
                self.phase = LifecyclePhase::Quiescing;
                runtime.quiesce();
                runtime.complete_shutdown();
                self.phase = LifecyclePhase::Shutdown;
                ShutdownDisposition::Clean
            }
            LifecyclePhase::New
            | LifecyclePhase::Initializing
            | LifecyclePhase::Quiescing
            | LifecyclePhase::Failed => ShutdownDisposition::NotRunning,
        }
    }
}

impl Default for LifecycleCoordinator {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn failed_initialization_never_enters_running() {
        let mut lifecycle = LifecycleCoordinator::new();

        assert_eq!(
            lifecycle.initialize(StartupRequest {
                inject_failure: true,
            }),
            Err(StartupError::InjectedFailure)
        );
        assert_eq!(lifecycle.phase(), LifecyclePhase::Failed);
    }

    #[test]
    fn clean_shutdown_is_idempotent() {
        let mut lifecycle = LifecycleCoordinator::new();
        lifecycle
            .initialize(StartupRequest {
                inject_failure: false,
            })
            .unwrap();
        let mut runtime = RuntimeCore::new();

        assert_eq!(lifecycle.shutdown(&mut runtime), ShutdownDisposition::Clean);
        assert_eq!(lifecycle.shutdown(&mut runtime), ShutdownDisposition::Clean);
    }
}
