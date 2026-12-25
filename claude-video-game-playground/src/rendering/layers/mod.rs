//! Stable visual composition layers for presentation-only draw ordering.

/// A coarse, explicit order for visual composition. Order is part of the
/// renderer contract; callers cannot accidentally rely on submission order
/// across unrelated layers.
#[derive(Clone, Copy, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]
pub enum RenderLayer {
    Background,
    Terrain,
    WorldDetail,
    Actors,
    Foreground,
    Effects,
    Ui,
}

impl RenderLayer {
    #[must_use]
    pub const fn sort_rank(self) -> u8 {
        match self {
            Self::Background => 0,
            Self::Terrain => 1,
            Self::WorldDetail => 2,
            Self::Actors => 3,
            Self::Foreground => 4,
            Self::Effects => 5,
            Self::Ui => 6,
        }
    }
}
