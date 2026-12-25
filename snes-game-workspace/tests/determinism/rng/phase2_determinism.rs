//! End-to-end regression coverage for Phase 2 deterministic primitives.

use procedural_snes_plus_game::generation::{
    deterministic_rng::Xoshiro256PlusPlus,
    master_seed::MasterSeed,
    rng_streams::{NamedStream, StreamDomain, derive_rng},
    stable_hashing::{StableHashValue, derive},
    stream_derivation::StreamIdentityPart::{Number, Text},
};

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

#[test]
fn phase2_golden_vectors_are_frozen() {
    let master =
        MasterSeed::from_hex("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f")
            .unwrap();
    let hash = derive(
        "test.vector",
        &[
            StableHashValue::Seed(master),
            StableHashValue::Text("alpha"),
            StableHashValue::U64(0x0102_0304_0506_0708),
        ],
    )
    .unwrap();
    let mut rng = Xoshiro256PlusPlus::from_seed(hash).unwrap();
    let stream = NamedStream::new(
        StreamDomain::NpcAppearance,
        "generator-v1",
        &[Text("npc"), Number(42)],
    );
    let mut named_rng = derive_rng(master, stream).unwrap();

    let vector = format!(
        "{}:{}:{}:{}",
        hex(&hash),
        rng.next_u64(),
        rng.next_u64(),
        named_rng.next_u64()
    );
    assert_eq!(
        vector,
        "6cbdece09630512ad79f53b5edde47be69720b96cb3a51b6fa8a4222f91a6858:17461238861336025617:8122018314952456857:6366106357703266521"
    );
}

#[test]
fn independent_streams_survive_extra_draws_elsewhere() {
    let master = MasterSeed::from_bytes([0x39; 32]);
    let a = NamedStream::new(StreamDomain::Loot, "generator-v1", &[Number(3)]);
    let b = NamedStream::new(StreamDomain::Enemies, "generator-v1", &[Number(3)]);

    let mut a_rng = derive_rng(master, a).unwrap();
    let mut b_rng = derive_rng(master, b).unwrap();
    let expected_b = b_rng.next_u64();
    for _ in 0..1_000 {
        a_rng.next_u64();
    }

    let mut replay_b = derive_rng(master, b).unwrap();
    assert_eq!(replay_b.next_u64(), expected_b);
}
