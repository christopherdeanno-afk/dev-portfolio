//! Versioned, integrity-checked local-save foundations.
//!
//! The v1 surface persists an explicit manifest and opaque, canonically ordered
//! state chunks. Gameplay state DTOs, compression, cloud sync, and migrations
//! are intentionally separate later owners.

pub mod atomic_write;
pub mod backups;
pub mod compatibility;
pub mod integrity;
pub mod manifest;
pub mod recovery;
pub mod serialization;
