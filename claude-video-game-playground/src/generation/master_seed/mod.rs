//! Immutable 256-bit world seed identity.

use core::fmt;

/// The exact byte width of a persisted master seed.
pub const MASTER_SEED_BYTES: usize = 32;

/// The persistent root identity for every deterministic generation stream.
///
/// `MasterSeed` is deliberately just bytes: generating a new value is the only
/// place this phase reads OS entropy. Replaying or deriving from a value never
/// reads entropy, wall time, locale, or machine state.
#[derive(Clone, Copy, Debug, Eq, Hash, PartialEq)]
pub struct MasterSeed([u8; MASTER_SEED_BYTES]);

/// Errors while parsing or creating a master seed.
#[derive(Debug)]
pub enum MasterSeedError {
    /// A hexadecimal seed code did not contain exactly 64 ASCII digits.
    InvalidHexLength { actual: usize },
    /// A character in a hexadecimal seed code was invalid.
    InvalidHexCharacter { index: usize, character: char },
    /// The operating system could not provide fresh random bytes.
    Entropy(getrandom::Error),
}

impl fmt::Display for MasterSeedError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidHexLength { actual } => write!(
                formatter,
                "master seed must contain exactly {} hexadecimal characters, found {actual}",
                MASTER_SEED_BYTES * 2
            ),
            Self::InvalidHexCharacter { index, character } => {
                write!(
                    formatter,
                    "invalid hexadecimal character {character:?} at index {index}"
                )
            }
            Self::Entropy(error) => write!(formatter, "could not obtain OS entropy: {error}"),
        }
    }
}

impl std::error::Error for MasterSeedError {}

impl MasterSeed {
    /// Creates a seed from an already persisted or test-injected byte value.
    #[must_use]
    pub const fn from_bytes(bytes: [u8; MASTER_SEED_BYTES]) -> Self {
        Self(bytes)
    }

    /// Obtains a fresh seed from the operating system's random source.
    ///
    /// This function is for *new-world creation* only. It must never be used
    /// by replay, save loading, or a deterministic generation path.
    pub fn generate() -> Result<Self, MasterSeedError> {
        let mut bytes = [0_u8; MASTER_SEED_BYTES];
        getrandom::fill(&mut bytes).map_err(MasterSeedError::Entropy)?;
        Ok(Self(bytes))
    }

    /// Returns the exact persisted seed bytes.
    #[must_use]
    pub const fn as_bytes(&self) -> &[u8; MASTER_SEED_BYTES] {
        &self.0
    }

    /// Parses a strict, lowercase-or-uppercase, 64-character hexadecimal code.
    pub fn from_hex(value: &str) -> Result<Self, MasterSeedError> {
        if value.len() != MASTER_SEED_BYTES * 2 {
            return Err(MasterSeedError::InvalidHexLength {
                actual: value.len(),
            });
        }

        let mut bytes = [0_u8; MASTER_SEED_BYTES];
        for (index, pair) in value.as_bytes().chunks_exact(2).enumerate() {
            let high = decode_hex_digit(pair[0], index * 2, value)?;
            let low = decode_hex_digit(pair[1], index * 2 + 1, value)?;
            bytes[index] = (high << 4) | low;
        }
        Ok(Self(bytes))
    }

    /// Formats a stable, lowercase, 64-character hexadecimal seed code.
    #[must_use]
    pub fn to_hex(self) -> String {
        const HEX: &[u8; 16] = b"0123456789abcdef";

        let mut result = String::with_capacity(MASTER_SEED_BYTES * 2);
        for byte in self.0 {
            result.push(char::from(HEX[usize::from(byte >> 4)]));
            result.push(char::from(HEX[usize::from(byte & 0x0f)]));
        }
        result
    }
}

impl fmt::Display for MasterSeed {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(&self.to_hex())
    }
}

fn decode_hex_digit(byte: u8, index: usize, original: &str) -> Result<u8, MasterSeedError> {
    match byte {
        b'0'..=b'9' => Ok(byte - b'0'),
        b'a'..=b'f' => Ok(byte - b'a' + 10),
        b'A'..=b'F' => Ok(byte - b'A' + 10),
        _ => Err(MasterSeedError::InvalidHexCharacter {
            index,
            character: original.as_bytes()[index] as char,
        }),
    }
}

#[cfg(test)]
mod tests {
    use super::{MASTER_SEED_BYTES, MasterSeed, MasterSeedError};

    #[test]
    fn exact_bytes_round_trip_through_lowercase_hex() {
        let bytes = core::array::from_fn(|index| index as u8);
        let seed = MasterSeed::from_bytes(bytes);

        assert_eq!(
            seed.to_hex(),
            "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f"
        );
        assert_eq!(MasterSeed::from_hex(&seed.to_hex()).unwrap(), seed);
        assert_eq!(
            MasterSeed::from_hex(&seed.to_hex().to_uppercase()).unwrap(),
            seed
        );
    }

    #[test]
    fn parser_rejects_noncanonical_width_and_digits() {
        assert!(matches!(
            MasterSeed::from_hex("00"),
            Err(MasterSeedError::InvalidHexLength { actual: 2 })
        ));

        let mut value = "0".repeat(MASTER_SEED_BYTES * 2);
        value.replace_range(3..4, "g");
        assert!(matches!(
            MasterSeed::from_hex(&value),
            Err(MasterSeedError::InvalidHexCharacter { index: 3, .. })
        ));
    }
}
