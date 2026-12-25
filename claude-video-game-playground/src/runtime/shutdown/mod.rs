//! Ordered runtime quiesce and teardown state.

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum ShutdownDisposition {
    Clean,
    NotRunning,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum ShutdownPhase {
    Active,
    Quiesced,
    Complete,
}

#[derive(Clone, Copy, Debug)]
pub(crate) struct ShutdownCoordinator {
    phase: ShutdownPhase,
}

impl ShutdownCoordinator {
    pub(crate) fn new() -> Self {
        Self {
            phase: ShutdownPhase::Active,
        }
    }

    pub(crate) fn quiesce(&mut self) {
        if self.phase == ShutdownPhase::Active {
            self.phase = ShutdownPhase::Quiesced;
        }
    }

    pub(crate) fn complete(&mut self) {
        if self.phase == ShutdownPhase::Quiesced {
            self.phase = ShutdownPhase::Complete;
        }
    }

    pub(crate) fn accepts_new_work(&self) -> bool {
        self.phase == ShutdownPhase::Active
    }
}
