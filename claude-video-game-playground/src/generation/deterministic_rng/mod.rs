//! Frozen project-owned xoshiro256++ v1 random-number generator.

use core::fmt;

/// The stable algorithm identifier for this implementation.
pub const XOSHIRO256_PLUS_PLUS_V1: &str = "xoshiro256++-v1";

/// A deterministic xoshiro256++ stream backed by four nonzero `u64` words.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Xoshiro256PlusPlus {
    state: [u64; 4],
}

/// Errors from the deterministic sampling helpers.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum DeterministicRngError {
    /// xoshiro256++ has a forbidden all-zero state.
    ZeroState,
    /// A bounded sample was asked to choose from an empty range.
    EmptyRange,
    /// A weighted pool contained no positive total weight.
    EmptyWeight,
    /// Summing a weighted pool overflowed a `u64`.
    WeightOverflow,
}

impl fmt::Display for DeterministicRngError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::ZeroState => formatter.write_str("xoshiro256++ state cannot be all zero"),
            Self::EmptyRange => formatter.write_str("random range upper bound must be nonzero"),
            Self::EmptyWeight => {
                formatter.write_str("weighted selection needs a positive total weight")
            }
            Self::WeightOverflow => formatter.write_str("weighted selection total exceeds u64"),
        }
    }
}

impl std::error::Error for DeterministicRngError {}

impl Xoshiro256PlusPlus {
    /// Creates a generator from four little-endian state words.
    pub fn from_seed(seed: [u8; 32]) -> Result<Self, DeterministicRngError> {
        let state = core::array::from_fn(|index| {
            let start = index * 8;
            u64::from_le_bytes(
                seed[start..start + 8]
                    .try_into()
                    .expect("fixed-width slice"),
            )
        });
        Self::from_state(state)
    }

    /// Creates a generator from frozen state words, rejecting the invalid state.
    pub fn from_state(state: [u64; 4]) -> Result<Self, DeterministicRngError> {
        if state == [0; 4] {
            return Err(DeterministicRngError::ZeroState);
        }
        Ok(Self { state })
    }

    /// Returns the next full-width output and advances exactly once.
    pub fn next_u64(&mut self) -> u64 {
        let result = self.state[0]
            .wrapping_add(self.state[3])
            .rotate_left(23)
            .wrapping_add(self.state[0]);

        let temporary = self.state[1] << 17;
        self.state[2] ^= self.state[0];
        self.state[3] ^= self.state[1];
        self.state[1] ^= self.state[2];
        self.state[0] ^= self.state[3];
        self.state[2] ^= temporary;
        self.state[3] = self.state[3].rotate_left(45);

        result
    }

    /// Samples uniformly from `0..upper_bound` without modulo bias.
    pub fn next_bounded_u64(&mut self, upper_bound: u64) -> Result<u64, DeterministicRngError> {
        if upper_bound == 0 {
            return Err(DeterministicRngError::EmptyRange);
        }

        // Lemire's multiply-high method, with deterministic rejection of the
        // small low-value interval that would otherwise create modulo bias.
        let rejection_threshold = upper_bound.wrapping_neg() % upper_bound;
        loop {
            let product = u128::from(self.next_u64()) * u128::from(upper_bound);
            let low = product as u64;
            if low >= rejection_threshold {
                return Ok((product >> 64) as u64);
            }
        }
    }

    /// Performs an in-place deterministic Fisher-Yates shuffle.
    pub fn shuffle<T>(&mut self, values: &mut [T]) -> Result<(), DeterministicRngError> {
        for last in (1..values.len()).rev() {
            let selected = self.next_bounded_u64((last + 1) as u64)? as usize;
            values.swap(last, selected);
        }
        Ok(())
    }

    /// Selects an index using nonnegative integer weights without float math.
    ///
    /// Callers must establish a canonical candidate order before passing the
    /// weights; this helper deliberately preserves the supplied order.
    pub fn choose_weighted_index(
        &mut self,
        weights: &[u64],
    ) -> Result<usize, DeterministicRngError> {
        let total = weights.iter().try_fold(0_u64, |total, weight| {
            total
                .checked_add(*weight)
                .ok_or(DeterministicRngError::WeightOverflow)
        })?;
        if total == 0 {
            return Err(DeterministicRngError::EmptyWeight);
        }

        let ticket = self.next_bounded_u64(total)?;
        let mut cumulative = 0_u64;
        for (index, weight) in weights.iter().enumerate() {
            cumulative += weight;
            if ticket < cumulative {
                return Ok(index);
            }
        }

        // The checked total and `ticket < total` make this unreachable.
        unreachable!("weighted selection must resolve inside its total")
    }

    /// Exposes the state for a test vector or explicit replay checkpoint only.
    #[must_use]
    pub const fn state(&self) -> [u64; 4] {
        self.state
    }
}

#[cfg(test)]
mod tests {
    use super::{DeterministicRngError, Xoshiro256PlusPlus};

    #[test]
    fn zero_state_is_rejected() {
        assert_eq!(
            Xoshiro256PlusPlus::from_seed([0; 32]),
            Err(DeterministicRngError::ZeroState)
        );
    }

    #[test]
    fn bounded_sampling_and_weighted_selection_validate_empty_inputs() {
        let mut rng = Xoshiro256PlusPlus::from_state([1, 2, 3, 4]).unwrap();
        assert_eq!(
            rng.next_bounded_u64(0),
            Err(DeterministicRngError::EmptyRange)
        );
        assert_eq!(
            rng.choose_weighted_index(&[0, 0]),
            Err(DeterministicRngError::EmptyWeight)
        );
    }

    #[test]
    fn shuffle_is_a_permutation() {
        let mut rng = Xoshiro256PlusPlus::from_state([1, 2, 3, 4]).unwrap();
        let mut values = [0, 1, 2, 3, 4, 5];
        rng.shuffle(&mut values).unwrap();
        values.sort_unstable();
        assert_eq!(values, [0, 1, 2, 3, 4, 5]);
    }
}
