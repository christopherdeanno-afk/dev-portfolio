//! Named, independently derived deterministic random streams.

use core::fmt;

use crate::generation::{
    deterministic_rng::{DeterministicRngError, Xoshiro256PlusPlus},
    master_seed::MasterSeed,
    stable_hashing::StableHashError,
    stream_derivation::{StreamDerivation, StreamIdentityPart, derive_child_seed},
};

/// A stable logical stream family. `Custom` remains explicit and canonical.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum StreamDomain<'a> {
    Overworld,
    Region,
    Town,
    NpcIdentity,
    NpcAppearance,
    NpcHistory,
    NpcRelationships,
    Narrative,
    DungeonLayout,
    DungeonRooms,
    DungeonCorridors,
    Encounters,
    Enemies,
    Loot,
    Traps,
    Puzzles,
    Secrets,
    Bosses,
    Custom(&'a str),
}

impl<'a> StreamDomain<'a> {
    /// Returns the canonical persisted spelling for this family.
    #[must_use]
    pub const fn as_str(self) -> &'a str {
        match self {
            Self::Overworld => "overworld",
            Self::Region => "region",
            Self::Town => "town",
            Self::NpcIdentity => "npc.identity",
            Self::NpcAppearance => "npc.appearance",
            Self::NpcHistory => "npc.history",
            Self::NpcRelationships => "npc.relationships",
            Self::Narrative => "narrative",
            Self::DungeonLayout => "dungeon.layout",
            Self::DungeonRooms => "dungeon.rooms",
            Self::DungeonCorridors => "dungeon.corridors",
            Self::Encounters => "encounters",
            Self::Enemies => "enemies",
            Self::Loot => "loot",
            Self::Traps => "traps",
            Self::Puzzles => "puzzles",
            Self::Secrets => "secrets",
            Self::Bosses => "bosses",
            Self::Custom(value) => value,
        }
    }
}

/// Full identity for a named stream.
#[derive(Clone, Copy, Debug)]
pub struct NamedStream<'a> {
    pub domain: StreamDomain<'a>,
    pub generator_version: &'a str,
    pub identity: &'a [StreamIdentityPart<'a>],
}

impl<'a> NamedStream<'a> {
    /// Constructs a request whose identity is independent of execution order.
    #[must_use]
    pub const fn new(
        domain: StreamDomain<'a>,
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

/// Failure while turning a named stream identity into a random generator.
#[derive(Debug)]
pub enum NamedStreamError {
    Derivation(StableHashError),
    InvalidRngState(DeterministicRngError),
}

impl fmt::Display for NamedStreamError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Derivation(error) => write!(formatter, "named stream derivation failed: {error}"),
            Self::InvalidRngState(error) => write!(formatter, "named stream state failed: {error}"),
        }
    }
}

impl std::error::Error for NamedStreamError {}

/// Creates one independent xoshiro256++ stream from a stable named identity.
///
/// No parent stream is consumed, so adding draws to one named stream cannot
/// perturb any other one.
pub fn derive_rng(
    master_seed: MasterSeed,
    stream: NamedStream<'_>,
) -> Result<Xoshiro256PlusPlus, NamedStreamError> {
    let child_seed = derive_child_seed(
        master_seed,
        StreamDerivation::new(
            stream.domain.as_str(),
            stream.generator_version,
            stream.identity,
        ),
    )
    .map_err(NamedStreamError::Derivation)?;
    Xoshiro256PlusPlus::from_seed(child_seed).map_err(NamedStreamError::InvalidRngState)
}

#[cfg(test)]
mod tests {
    use super::{NamedStream, StreamDomain, derive_rng};
    use crate::generation::{
        master_seed::MasterSeed,
        stream_derivation::StreamIdentityPart::{Number, Text},
    };

    #[test]
    fn named_streams_are_isolated_from_each_others_draw_count() {
        let master = MasterSeed::from_bytes([0x6a; 32]);
        let overworld = NamedStream::new(StreamDomain::Overworld, "generator-v1", &[Number(9)]);
        let town = NamedStream::new(
            StreamDomain::Town,
            "generator-v1",
            &[Text("region-east"), Number(9)],
        );

        let mut first_overworld = derive_rng(master, overworld).unwrap();
        let mut first_town = derive_rng(master, town).unwrap();
        let expected_town = first_town.next_u64();

        for _ in 0..100 {
            first_overworld.next_u64();
        }
        let next_town = first_town.next_u64();

        let mut second_town = derive_rng(master, town).unwrap();
        assert_eq!(second_town.next_u64(), expected_town);
        assert_eq!(second_town.next_u64(), next_town);
    }
}
