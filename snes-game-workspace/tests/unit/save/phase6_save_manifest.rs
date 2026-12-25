//! Public API tests for the bounded v1 manifest/codec contract.

use procedural_snes_plus_game::{
    generation::master_seed::MasterSeed,
    save::{
        compatibility::{CompatibilityRoute, route_format_version},
        manifest::{SaveChunk, SaveManifest, SaveVersionSet},
        serialization::{SaveCodecError, decode, encode},
    },
};

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

fn manifest_with_chunks(chunks: Vec<SaveChunk>) -> SaveManifest {
    SaveManifest::new(
        "dev-build-1",
        MasterSeed::from_bytes([0x55; 32]),
        SaveVersionSet::current_v1(),
        chunks,
    )
    .unwrap()
}

#[test]
fn manifest_encoding_is_canonical_and_round_trips() {
    let first = manifest_with_chunks(vec![
        SaveChunk::new("world.state", vec![9, 8, 7]).unwrap(),
        SaveChunk::new("player.state", vec![1, 2]).unwrap(),
    ]);
    let second = manifest_with_chunks(vec![
        SaveChunk::new("player.state", vec![1, 2]).unwrap(),
        SaveChunk::new("world.state", vec![9, 8, 7]).unwrap(),
    ]);

    let first_bytes = encode(&first).unwrap();
    assert_eq!(first_bytes, encode(&second).unwrap());
    assert_eq!(decode(&first_bytes).unwrap(), first);
    assert_eq!(
        hex(&procedural_snes_plus_game::save::integrity::hash_envelope(&first_bytes).unwrap()),
        "2598743da38723d6c97562f4d07dbb6caed6b352761459a45a4961db060b8f27"
    );
}

#[test]
fn malformed_and_future_bytes_fail_without_a_fallback_guess() {
    let manifest = manifest_with_chunks(vec![SaveChunk::new("player.state", vec![1]).unwrap()]);
    let mut future = encode(&manifest).unwrap();
    future[8..10].copy_from_slice(&2_u16.to_le_bytes());
    let body_length = future.len() - 32;
    let hash =
        procedural_snes_plus_game::save::integrity::hash_envelope(&future[..body_length]).unwrap();
    future[body_length..].copy_from_slice(&hash);

    assert_eq!(
        decode(&future),
        Err(SaveCodecError::FutureVersion { found: 2 })
    );
    assert_eq!(route_format_version(1), CompatibilityRoute::DirectV1);
    assert_eq!(
        route_format_version(2),
        CompatibilityRoute::FutureVersion { found: 2 }
    );
    assert!(matches!(
        decode(&future[..12]),
        Err(SaveCodecError::UnexpectedEnd)
    ));
}
