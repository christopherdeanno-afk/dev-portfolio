//! One authoritative simulation tick with no gameplay or platform dependencies.

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct AuthoritativeState {
    tick: u64,
}

impl AuthoritativeState {
    pub const fn initial() -> Self {
        Self { tick: 0 }
    }

    pub const fn tick(&self) -> u64 {
        self.tick
    }

    #[cfg(test)]
    pub(crate) const fn at_tick(tick: u64) -> Self {
        Self { tick }
    }
}

#[derive(Clone, Copy, Debug, Default)]
pub struct FixedStep;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum FixedStepError {
    TickOverflow,
}

impl FixedStep {
    /// Advances the sole Phase 1 authoritative field exactly once.
    pub fn advance(&self, state: &mut AuthoritativeState) -> Result<(), FixedStepError> {
        state.tick = state
            .tick
            .checked_add(1)
            .ok_or(FixedStepError::TickOverflow)?;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn one_fixed_step_advances_exactly_one_tick() {
        let mut state = AuthoritativeState::initial();

        FixedStep.advance(&mut state).unwrap();

        assert_eq!(state.tick(), 1);
    }

    #[test]
    fn overflow_is_an_explicit_failure() {
        let mut state = AuthoritativeState::at_tick(u64::MAX);

        assert_eq!(
            FixedStep.advance(&mut state),
            Err(FixedStepError::TickOverflow)
        );
    }
}
