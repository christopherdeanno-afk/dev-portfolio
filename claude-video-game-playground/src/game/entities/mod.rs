//! Data-neutral local actor identity and lifecycle primitives.
//!
//! These types deliberately stop short of an ECS, content registry, AI model,
//! persistence format, or generated spawn system. They give the local game a
//! deterministic way to own runtime actors while those future systems remain
//! separate owners.

pub mod core;
pub(crate) mod lifecycle;
