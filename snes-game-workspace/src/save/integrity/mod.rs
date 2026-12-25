//! Project-owned save chunk and envelope integrity hashes.

use core::fmt;

use crate::generation::stable_hashing::{StableHashError, StableHashValue, derive};

/// Computes the v1 integrity hash for one named serialized chunk.
pub fn hash_chunk(id: &str, bytes: &[u8]) -> Result<[u8; 32], SaveIntegrityError> {
    derive(
        "save.chunk.integrity.v1",
        &[StableHashValue::Text(id), StableHashValue::Bytes(bytes)],
    )
    .map_err(SaveIntegrityError::StableHash)
}

/// Computes the v1 integrity hash for the complete encoded body before its trailer.
pub fn hash_envelope(body: &[u8]) -> Result<[u8; 32], SaveIntegrityError> {
    derive(
        "save.envelope.integrity.v1",
        &[StableHashValue::Bytes(body)],
    )
    .map_err(SaveIntegrityError::StableHash)
}

/// Failure while applying the fixed save-integrity contract.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum SaveIntegrityError {
    StableHash(StableHashError),
}

impl fmt::Display for SaveIntegrityError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::StableHash(error) => write!(formatter, "save integrity hashing failed: {error}"),
        }
    }
}

impl std::error::Error for SaveIntegrityError {}
