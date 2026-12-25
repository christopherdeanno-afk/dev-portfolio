//! Non-authoritative monotonic clocks for platform presentation scheduling.

/// A monotonic host-time source. Its value is never simulation truth.
pub trait MonotonicClock {
    /// Returns elapsed host microseconds from an arbitrary monotonic origin.
    fn elapsed_micros(&self) -> u64;
}

/// A deterministic manually advanced clock for headless and mock execution.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct ManualClock {
    elapsed_micros: u64,
}

impl ManualClock {
    #[must_use]
    pub const fn new() -> Self {
        Self { elapsed_micros: 0 }
    }

    /// Advances presentation time explicitly, saturating rather than wrapping.
    pub fn advance_micros(&mut self, elapsed_micros: u64) {
        self.elapsed_micros = self.elapsed_micros.saturating_add(elapsed_micros);
    }
}

impl MonotonicClock for ManualClock {
    fn elapsed_micros(&self) -> u64 {
        self.elapsed_micros
    }
}
