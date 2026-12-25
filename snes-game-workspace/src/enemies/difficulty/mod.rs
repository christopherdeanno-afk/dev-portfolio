//! Immutable authored encounter-difficulty profiles.
//!
//! These profiles provide content-owned pressure and budget signals. They do
//! not prescribe health values, damage values, timing, or runtime AI.

/// Stable difficulty semantics selected for one generated encounter plan.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct EnemyDifficultyProfileDefinition {
    id: String,
    dungeon_slots: Vec<u8>,
    epoch_min: u8,
    epoch_max: u8,
    budget_micros: u64,
    pressure_tags: Vec<String>,
    design_note: String,
    selection_weight_micros: u64,
}

impl EnemyDifficultyProfileDefinition {
    #[allow(clippy::too_many_arguments)]
    #[must_use]
    pub(crate) fn from_authored_record(
        id: String,
        dungeon_slots: Vec<u8>,
        epoch_min: u8,
        epoch_max: u8,
        budget_micros: u64,
        pressure_tags: Vec<String>,
        design_note: String,
        selection_weight_micros: u64,
    ) -> Self {
        Self {
            id,
            dungeon_slots,
            epoch_min,
            epoch_max,
            budget_micros,
            pressure_tags,
            design_note,
            selection_weight_micros,
        }
    }

    #[must_use]
    pub fn id(&self) -> &str {
        &self.id
    }

    #[must_use]
    pub const fn budget_micros(&self) -> u64 {
        self.budget_micros
    }

    #[must_use]
    pub fn pressure_tags(&self) -> &[String] {
        &self.pressure_tags
    }

    #[must_use]
    pub fn design_note(&self) -> &str {
        &self.design_note
    }

    #[must_use]
    pub const fn selection_weight_micros(&self) -> u64 {
        self.selection_weight_micros
    }

    #[must_use]
    pub fn supports(&self, dungeon_slot: u8, epoch: u8) -> bool {
        self.dungeon_slots.contains(&dungeon_slot)
            && (self.epoch_min..=self.epoch_max).contains(&epoch)
    }

    #[must_use]
    pub fn has_required_fields(&self) -> bool {
        !self.dungeon_slots.is_empty()
            && self.epoch_min <= self.epoch_max
            && (1..=12).contains(&self.epoch_min)
            && (1..=12).contains(&self.epoch_max)
            && self.budget_micros > 0
            && !self.pressure_tags.is_empty()
            && !self.design_note.trim().is_empty()
            && self.selection_weight_micros > 0
    }
}
