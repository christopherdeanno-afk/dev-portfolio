//! Versioned canonical BLAKE3 derivation.
//!
//! All textual fields in v1 are printable ASCII. ASCII is a canonical subset
//! of UTF-8, avoiding Unicode-normalization and locale ambiguity in persisted
//! generator identities. A future broader text policy requires a new version.

use core::fmt;

use blake3::Hasher;

use crate::generation::master_seed::MasterSeed;

/// The frozen v1 prefix included in every stable derivation input.
pub const STABLE_HASH_V1_PREFIX: &[u8] = b"procedural-snes-plus-game/stable-hash/v1\0";

const TYPE_FIELD_COUNT: u8 = 0x01;
const TYPE_DOMAIN: u8 = 0x02;
const TYPE_TEXT: u8 = 0x03;
const TYPE_U64: u8 = 0x04;
const TYPE_U32: u8 = 0x05;
const TYPE_BYTES: u8 = 0x06;
const TYPE_SEED: u8 = 0x07;
const TYPE_HASH: u8 = 0x08;

/// A value in a schema-defined stable-hash field sequence.
#[derive(Clone, Copy, Debug)]
pub enum StableHashValue<'a> {
    /// A canonical, printable-ASCII UTF-8 string.
    Text(&'a str),
    /// A 64-bit unsigned integer encoded little-endian.
    U64(u64),
    /// A 32-bit unsigned integer encoded little-endian.
    U32(u32),
    /// Arbitrary bytes with an explicit length prefix.
    Bytes(&'a [u8]),
    /// Exactly 32 raw master-seed bytes.
    Seed(MasterSeed),
    /// Exactly 32 raw BLAKE3 output bytes.
    Hash([u8; blake3::OUT_LEN]),
}

/// Validation failure for the frozen v1 canonical encoding.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum StableHashError {
    /// A domain or text field was empty where a nonempty field is required.
    EmptyText { field: &'static str },
    /// Text was not printable ASCII and is therefore not canonical in v1.
    NonCanonicalText { field: &'static str },
    /// A byte or text field could not fit in its u32 length prefix.
    FieldTooLong { field: &'static str, length: usize },
    /// There were too many fields to represent in the v1 field count.
    TooManyFields { count: usize },
}

impl fmt::Display for StableHashError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::EmptyText { field } => write!(formatter, "stable-hash {field} cannot be empty"),
            Self::NonCanonicalText { field } => write!(
                formatter,
                "stable-hash {field} must use printable ASCII in v1"
            ),
            Self::FieldTooLong { field, length } => write!(
                formatter,
                "stable-hash {field} length {length} exceeds the v1 u32 limit"
            ),
            Self::TooManyFields { count } => write!(
                formatter,
                "stable-hash field count {count} exceeds the v1 u32 limit"
            ),
        }
    }
}

impl std::error::Error for StableHashError {}

/// Computes a BLAKE3 output using the project-owned v1 canonical encoding.
///
/// `domain` and `fields` are intentionally separate: every caller owns a
/// fixed schema and supplies its fields in that schema's documented order.
pub fn derive(
    domain: &str,
    fields: &[StableHashValue<'_>],
) -> Result<[u8; blake3::OUT_LEN], StableHashError> {
    validate_text("domain", domain, true)?;
    if fields.len() > u32::MAX as usize {
        return Err(StableHashError::TooManyFields {
            count: fields.len(),
        });
    }

    let mut hasher = Hasher::new();
    hasher.update(STABLE_HASH_V1_PREFIX);
    write_tag_and_u32(&mut hasher, TYPE_FIELD_COUNT, fields.len() as u32);
    write_tag_and_text(&mut hasher, TYPE_DOMAIN, "domain", domain, true)?;

    for field in fields {
        match field {
            StableHashValue::Text(value) => {
                write_tag_and_text(&mut hasher, TYPE_TEXT, "text", value, false)?;
            }
            StableHashValue::U64(value) => {
                write_tag_and_bytes(&mut hasher, TYPE_U64, &value.to_le_bytes())
            }
            StableHashValue::U32(value) => {
                write_tag_and_bytes(&mut hasher, TYPE_U32, &value.to_le_bytes())
            }
            StableHashValue::Bytes(value) => {
                write_tag_and_len_prefixed_bytes(&mut hasher, TYPE_BYTES, "bytes", value)?
            }
            StableHashValue::Seed(value) => {
                write_tag_and_bytes(&mut hasher, TYPE_SEED, value.as_bytes());
            }
            StableHashValue::Hash(value) => write_tag_and_bytes(&mut hasher, TYPE_HASH, value),
        }
    }

    Ok(*hasher.finalize().as_bytes())
}

fn validate_text(
    field: &'static str,
    value: &str,
    require_nonempty: bool,
) -> Result<(), StableHashError> {
    if require_nonempty && value.is_empty() {
        return Err(StableHashError::EmptyText { field });
    }
    if !value.bytes().all(|byte| (0x20..=0x7e).contains(&byte)) {
        return Err(StableHashError::NonCanonicalText { field });
    }
    validate_len(field, value.len())
}

fn validate_len(field: &'static str, length: usize) -> Result<(), StableHashError> {
    if length > u32::MAX as usize {
        return Err(StableHashError::FieldTooLong { field, length });
    }
    Ok(())
}

fn write_tag_and_text(
    hasher: &mut Hasher,
    tag: u8,
    field: &'static str,
    value: &str,
    require_nonempty: bool,
) -> Result<(), StableHashError> {
    validate_text(field, value, require_nonempty)?;
    write_tag_and_len_prefixed_bytes(hasher, tag, field, value.as_bytes())
}

fn write_tag_and_len_prefixed_bytes(
    hasher: &mut Hasher,
    tag: u8,
    field: &'static str,
    value: &[u8],
) -> Result<(), StableHashError> {
    validate_len(field, value.len())?;
    hasher.update(&[tag]);
    hasher.update(&(value.len() as u32).to_le_bytes());
    hasher.update(value);
    Ok(())
}

fn write_tag_and_u32(hasher: &mut Hasher, tag: u8, value: u32) {
    write_tag_and_bytes(hasher, tag, &value.to_le_bytes());
}

fn write_tag_and_bytes(hasher: &mut Hasher, tag: u8, value: &[u8]) {
    hasher.update(&[tag]);
    hasher.update(value);
}

#[cfg(test)]
mod tests {
    use super::{StableHashError, StableHashValue, derive};
    use crate::generation::master_seed::MasterSeed;

    #[test]
    fn types_and_field_boundaries_cannot_collide() {
        let one_text = derive("test", &[StableHashValue::Text("12")]).unwrap();
        let two_text = derive(
            "test",
            &[StableHashValue::Text("1"), StableHashValue::Text("2")],
        )
        .unwrap();
        let number = derive("test", &[StableHashValue::U64(12)]).unwrap();

        assert_ne!(one_text, two_text);
        assert_ne!(one_text, number);
    }

    #[test]
    fn integer_encoding_is_little_endian_and_seed_is_raw() {
        let seed = MasterSeed::from_bytes([0x11; 32]);
        let first = derive(
            "test",
            &[
                StableHashValue::Seed(seed),
                StableHashValue::U64(0x0102_0304_0506_0708),
            ],
        )
        .unwrap();
        let second = derive(
            "test",
            &[
                StableHashValue::Seed(seed),
                StableHashValue::U64(0x0807_0605_0403_0201),
            ],
        )
        .unwrap();

        assert_ne!(first, second);
    }

    #[test]
    fn v1_rejects_noncanonical_text() {
        assert!(matches!(
            derive("", &[]),
            Err(StableHashError::EmptyText { field: "domain" })
        ));
        assert!(matches!(
            derive("r\nng", &[]),
            Err(StableHashError::NonCanonicalText { field: "domain" })
        ));
        assert!(matches!(
            derive("rng", &[StableHashValue::Text("café")]),
            Err(StableHashError::NonCanonicalText { field: "text" })
        ));
    }
}
