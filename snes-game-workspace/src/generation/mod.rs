//! Deterministic primitives used by future procedural-generation passes.
//!
//! This module provides seed identity, canonical derivation, independent random
//! streams, and the first bounded Valdoth semantic world-slice composition.
//! It does not yet create terrain, rooms, actors, assets, or persistent worlds.

pub mod deterministic_rng;
pub mod dungeons;
pub mod master_seed;
pub mod overworld;
pub mod rng_streams;
pub mod stable_hashing;
pub mod stream_derivation;
