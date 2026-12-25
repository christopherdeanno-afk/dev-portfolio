//! Immutable, authored enemy-archetype definitions.

/// Stable enemy semantics consumed by deterministic encounter planning.
///
/// This is a definition, not a spawned actor: it deliberately has no position,
/// health, collision shape, attack timings, or renderer state.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct EnemyArchetypeDefinition {
    id: String,
    dungeon_slots: Vec<u8>,
    floor_min: u16,
    floor_max: u16,
    selection_weight_micros: u64,
    family_refs: Vec<String>,
    role: String,
    behavior_refs: Vec<String>,
    loot_item_definition_refs: Vec<String>,
    presentation_requirement_ids: Vec<String>,
}

impl EnemyArchetypeDefinition {
    #[allow(clippy::too_many_arguments)]
    #[must_use]
    pub(crate) fn from_authored_record(
        id: String,
        dungeon_slots: Vec<u8>,
        floor_min: u16,
        floor_max: u16,
        selection_weight_micros: u64,
        family_refs: Vec<String>,
        role: String,
        behavior_refs: Vec<String>,
        loot_item_definition_refs: Vec<String>,
        presentation_requirement_ids: Vec<String>,
    ) -> Self {
        Self {
            id,
            dungeon_slots,
            floor_min,
            floor_max,
            selection_weight_micros,
            family_refs,
            role,
            behavior_refs,
            loot_item_definition_refs,
            presentation_requirement_ids,
        }
    }

    #[must_use]
    pub fn id(&self) -> &str {
        &self.id
    }

    #[must_use]
    pub fn role(&self) -> &str {
        &self.role
    }

    #[must_use]
    pub fn behavior_refs(&self) -> &[String] {
        &self.behavior_refs
    }

    #[must_use]
    pub(crate) fn dungeon_slots(&self) -> &[u8] {
        &self.dungeon_slots
    }

    #[must_use]
    pub fn family_refs(&self) -> &[String] {
        &self.family_refs
    }

    #[must_use]
    pub fn loot_item_definition_refs(&self) -> &[String] {
        &self.loot_item_definition_refs
    }

    #[must_use]
    pub fn presentation_requirement_ids(&self) -> &[String] {
        &self.presentation_requirement_ids
    }

    #[must_use]
    pub fn supports(&self, dungeon_slot: u8, floor_number: u16, family_ref: &str) -> bool {
        self.dungeon_slots.contains(&dungeon_slot)
            && (self.floor_min..=self.floor_max).contains(&floor_number)
            && self.family_refs.iter().any(|family| family == family_ref)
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
