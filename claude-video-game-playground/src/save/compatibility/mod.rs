//! Save-format compatibility routing for the bounded v1 reader.

use crate::save::manifest::SAVE_FORMAT_V1;

/// The explicit route selected from a save format number alone.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum CompatibilityRoute {
    /// This v1 reader can decode the document directly.
    DirectV1,
    /// A historical version requires an explicit migration implementation.
    MigrationRequired { found: u16 },
    /// A newer document must remain untouched by this reader.
    FutureVersion { found: u16 },
}

/// Selects a safe route without guessing from game build metadata.
#[must_use]
pub const fn route_format_version(found: u16) -> CompatibilityRoute {
    if found == SAVE_FORMAT_V1 {
        CompatibilityRoute::DirectV1
    } else if found < SAVE_FORMAT_V1 {
        CompatibilityRoute::MigrationRequired { found }
    } else {
        CompatibilityRoute::FutureVersion { found }
    }
}
