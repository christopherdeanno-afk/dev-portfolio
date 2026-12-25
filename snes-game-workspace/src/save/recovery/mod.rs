//! Explicit outcomes reported by local save recovery.

use crate::save::manifest::SaveManifest;

/// The verified source selected by recovery without silently inventing state.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum RecoveryOutcome {
    /// No files existed for this slot yet.
    NoSave,
    /// The primary decoded and remained the authoritative file.
    PrimaryIntact(SaveManifest),
    /// A committed transaction candidate replaced a missing/corrupt primary.
    CandidatePromoted(SaveManifest),
    /// The retained backup replaced a missing/corrupt primary.
    BackupRestored(SaveManifest),
}

impl RecoveryOutcome {
    /// Returns the loaded manifest when this outcome found one.
    #[must_use]
    pub fn manifest(&self) -> Option<&SaveManifest> {
        match self {
            Self::NoSave => None,
            Self::PrimaryIntact(manifest)
            | Self::CandidatePromoted(manifest)
            | Self::BackupRestored(manifest) => Some(manifest),
        }
    }
}
