//! Exact headless execution over the fixed-step owner.

use std::fmt;

use crate::runtime::fixed_step::{AuthoritativeState, FixedStep, FixedStepError};
use crate::runtime::shutdown::ShutdownCoordinator;
use crate::runtime::timing::SIMULATION_HZ;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum RuntimeError {
    NotAcceptingTicks,
    TickOverflow,
}

impl fmt::Display for RuntimeError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::NotAcceptingTicks => write!(formatter, "runtime is quiescing or shut down"),
            Self::TickOverflow => write!(formatter, "simulation tick counter overflowed"),
        }
    }
}

impl std::error::Error for RuntimeError {}

/// Single-writer deterministic runtime core. It accepts no host clock, renderer,
/// audio, input device, or network service; headless work is counted in ticks.
#[derive(Debug)]
pub struct RuntimeCore {
    fixed_step: FixedStep,
    authoritative_state: AuthoritativeState,
    shutdown: ShutdownCoordinator,
}

impl RuntimeCore {
    pub fn new() -> Self {
        debug_assert_eq!(SIMULATION_HZ, 60);
        Self {
            fixed_step: FixedStep,
            authoritative_state: AuthoritativeState::initial(),
            shutdown: ShutdownCoordinator::new(),
        }
    }

    pub fn authoritative_state(&self) -> &AuthoritativeState {
        &self.authoritative_state
    }

    /// Executes exactly `ticks` logical 60 Hz steps, without pacing.
    pub fn run_exact_ticks(&mut self, ticks: u64) -> Result<(), RuntimeError> {
        if !self.shutdown.accepts_new_work() {
            return Err(RuntimeError::NotAcceptingTicks);
        }

        for _ in 0..ticks {
            self.fixed_step
                .advance(&mut self.authoritative_state)
                .map_err(|error| match error {
                    FixedStepError::TickOverflow => RuntimeError::TickOverflow,
                })?;
        }
        Ok(())
    }

    pub(crate) fn quiesce(&mut self) {
        self.shutdown.quiesce();
    }

    pub(crate) fn complete_shutdown(&mut self) {
        self.shutdown.complete();
    }
}

impl Default for RuntimeCore {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn headless_runs_execute_exact_requested_tick_counts() {
        for ticks in [0, 1, 60, 600] {
            let mut runtime = RuntimeCore::new();
            runtime.run_exact_ticks(ticks).unwrap();
            assert_eq!(runtime.authoritative_state().tick(), ticks);
        }
    }

    #[test]
    fn quiesce_rejects_new_authoritative_ticks() {
        let mut runtime = RuntimeCore::new();
        runtime.quiesce();

        assert_eq!(
            runtime.run_exact_ticks(1),
            Err(RuntimeError::NotAcceptingTicks)
        );
    }
}
