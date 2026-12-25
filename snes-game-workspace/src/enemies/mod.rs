//! Runtime-facing enemy definition contracts.
//!
//! This owner deliberately describes immutable authored enemy records, not
//! active simulation actors. Encounter generation selects these definitions;
//! a later actor/runtime pass supplies movement, attacks, health, and assets.

pub mod archetypes;
pub mod behaviors;
pub mod difficulty;
