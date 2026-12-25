//! Canonical, versioned hashes of authoritative simulation state only.

use std::fmt;

use crate::runtime::AuthoritativeState;

pub const STATE_HASH_SCHEMA_VERSION: u16 = 1;
const HASH_DOMAIN: &[u8] = b"procedural-snes-plus.authoritative-state-hash.v1\0";

#[derive(Clone, Debug, Eq, PartialEq)]
pub struct StateHash {
    schema_version: u16,
    bytes: [u8; blake3::OUT_LEN],
}

impl StateHash {
    pub const fn schema_version(&self) -> u16 {
        self.schema_version
    }
}

impl fmt::Display for StateHash {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        for byte in self.bytes {
            write!(formatter, "{byte:02x}")?;
        }
        Ok(())
    }
}

/// Hashes only the canonical authoritative projection. Presentation, caches, and
/// diagnostics have no representation in this input and therefore cannot change it.
pub fn hash_authoritative_state(state: &AuthoritativeState) -> StateHash {
    let mut hasher = blake3::Hasher::new();
    hasher.update(HASH_DOMAIN);
    hasher.update(&STATE_HASH_SCHEMA_VERSION.to_be_bytes());
    hasher.update(&state.tick().to_be_bytes());

    StateHash {
        schema_version: STATE_HASH_SCHEMA_VERSION,
        bytes: *hasher.finalize().as_bytes(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn identical_authoritative_state_hashes_identically() {
        assert_eq!(
            hash_authoritative_state(&AuthoritativeState::at_tick(600)),
            hash_authoritative_state(&AuthoritativeState::at_tick(600))
        );
    }

    #[test]
    fn authoritative_mutation_changes_hash() {
        assert_ne!(
            hash_authoritative_state(&AuthoritativeState::at_tick(599)),
            hash_authoritative_state(&AuthoritativeState::at_tick(600))
        );
    }

    #[test]
    fn hash_schema_is_explicit() {
        assert_eq!(
            hash_authoritative_state(&AuthoritativeState::initial()).schema_version(),
            STATE_HASH_SCHEMA_VERSION
        );
    }

    #[test]
    fn golden_vector_for_six_hundred_ticks_is_stable() {
        assert_eq!(
            hash_authoritative_state(&AuthoritativeState::at_tick(600)).to_string(),
            "aa64b1952c2d52cd3d4ed9a6719e68ea3a5f29add847f69847ffbf70ce8378ca"
        );
    }
}
