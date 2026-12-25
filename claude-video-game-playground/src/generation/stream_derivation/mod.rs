//! Canonical child-seed derivation from a master seed and stable identity.

use crate::generation::{
    master_seed::MasterSeed,
    stable_hashing::{StableHashError, StableHashValue, derive},
};

/// Frozen schema identifier for child stream derivation.
pub const STREAM_DERIVATION_V1: &str = "stream-derivation-v1";

/// A typed component in a schema-defined stream identity path.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum StreamIdentityPart<'a> {
    /// A canonical printable-ASCII identity component.
    Text(&'a str),
    /// A nonnegative numeric identity component.
    Number(u64),
}

/// Complete derivation inputs for one independent named stream.
#[derive(Clone, Copy, Debug)]
pub struct StreamDerivation<'a> {
    /// The logical stream family, such as `overworld` or `npc.identity`.
    pub domain: &'a str,
    /// Version of the generator schema consuming this stream.
    pub generator_version: &'a str,
    /// Stable identity parts in their schema-defined order.
    pub identity: &'a [StreamIdentityPart<'a>],
}

impl<'a> StreamDerivation<'a> {
    /// Builds a typed stream derivation request.
    #[must_use]
    pub const fn new(
        domain: &'a str,
        generator_version: &'a str,
        identity: &'a [StreamIdentityPart<'a>],
    ) -> Self {
        Self {
            domain,
            generator_version,
            identity,
        }
    }
}

/// Derives a 256-bit child seed without consuming any mutable parent stream.
pub fn derive_child_seed(
    master_seed: MasterSeed,
    request: StreamDerivation<'_>,
) -> Result<[u8; 32], StableHashError> {
    let mut fields = Vec::with_capacity(4 + request.identity.len());
    fields.push(StableHashValue::Seed(master_seed));
    fields.push(StableHashValue::Text(STREAM_DERIVATION_V1));
    fields.push(StableHashValue::Text(request.domain));
    fields.push(StableHashValue::Text(request.generator_version));
    fields.push(StableHashValue::U32(
        u32::try_from(request.identity.len()).map_err(|_| StableHashError::TooManyFields {
            count: request.identity.len(),
        })?,
    ));
    for component in request.identity {
        fields.push(match component {
            StreamIdentityPart::Text(value) => StableHashValue::Text(value),
            StreamIdentityPart::Number(value) => StableHashValue::U64(*value),
        });
    }
    derive("generation.stream", &fields)
}

#[cfg(test)]
mod tests {
    use super::{StreamDerivation, StreamIdentityPart, derive_child_seed};
    use crate::generation::master_seed::MasterSeed;

    #[test]
    fn typed_and_ordered_identity_changes_the_child_seed() {
        let master = MasterSeed::from_bytes([0x42; 32]);
        let first = derive_child_seed(
            master,
            StreamDerivation::new(
                "town",
                "generator-v1",
                &[
                    StreamIdentityPart::Text("north"),
                    StreamIdentityPart::Number(7),
                ],
            ),
        )
        .unwrap();
        let second = derive_child_seed(
            master,
            StreamDerivation::new(
                "town",
                "generator-v1",
                &[
                    StreamIdentityPart::Number(7),
                    StreamIdentityPart::Text("north"),
                ],
            ),
        )
        .unwrap();

        assert_ne!(first, second);
    }
}
