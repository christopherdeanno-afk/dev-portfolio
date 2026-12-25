//! Stable session-local actor identity.

/// Identity of one runtime actor within a single local game session.
///
/// This is neither an authored content ID nor a persistent save identity.
/// IDs are allocated deterministically in spawn order and are not reused while
/// the containing session remains alive.
#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd)]
pub struct LocalEntityId(u32);

impl LocalEntityId {
    pub(crate) const fn from_raw(value: u32) -> Option<Self> {
        if value == 0 { None } else { Some(Self(value)) }
    }

    #[must_use]
    pub const fn value(self) -> u32 {
        self.0
    }
}
