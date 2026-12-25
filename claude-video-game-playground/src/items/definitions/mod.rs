//! Immutable, authored item-definition semantics.

/// Stable item semantics that can be selected as encounter loot.
///
/// This is deliberately not an item instance. Discovery location, ownership,
/// upgrades, quantity, condition, and inventory placement belong to later
/// runtime/instance owners.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct ItemDefinition {
    id: String,
    dungeon_slots: Vec<u8>,
    floor_min: u16,
    floor_max: u16,
    selection_weight_micros: u64,
    category: String,
    display_name_seed: String,
    rarity_ref: String,
    presentation_requirement_ids: Vec<String>,
}

impl ItemDefinition {
    #[allow(clippy::too_many_arguments)]
    #[must_use]
    pub(crate) fn from_authored_record(
        id: String,
        dungeon_slots: Vec<u8>,
        floor_min: u16,
        floor_max: u16,
        selection_weight_micros: u64,
        category: String,
        display_name_seed: String,
        rarity_ref: String,
        presentation_requirement_ids: Vec<String>,
    ) -> Self {
        Self {
            id,
            dungeon_slots,
            floor_min,
            floor_max,
            selection_weight_micros,
            category,
            display_name_seed,
            rarity_ref,
            presentation_requirement_ids,
        }
    }

    #[must_use]
    pub fn id(&self) -> &str {
        &self.id
    }

    #[must_use]
    pub fn category(&self) -> &str {
        &self.category
    }

    #[must_use]
    pub fn display_name_seed(&self) -> &str {
        &self.display_name_seed
    }

    #[must_use]
    pub fn rarity_ref(&self) -> &str {
        &self.rarity_ref
    }

    #[must_use]
    pub fn presentation_requirement_ids(&self) -> &[String] {
        &self.presentation_requirement_ids
    }

    #[must_use]
    pub fn supports(&self, dungeon_slot: u8, floor_number: u16) -> bool {
        self.dungeon_slots.contains(&dungeon_slot)
            && (self.floor_min..=self.floor_max).contains(&floor_number)
    }

    #[must_use]
    pub const fn has_valid_floor_range(&self) -> bool {
        self.floor_min <= self.floor_max
    }

    #[must_use]
    pub const fn selection_weight_micros(&self) -> u64 {
        self.selection_weight_micros
    }
}
