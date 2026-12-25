//! Immutable authored enemy-behavior definitions.
//!
//! A behavior records how an encounter communicates danger and the authored
//! counterplay available to the player. It is not an active AI state, attack
//! implementation, timing table, or damage model.

/// Stable behavior semantics consumed by the dungeon combat-intent bridge.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct EnemyBehaviorDefinition {
    id: String,
    dungeon_slots: Vec<u8>,
    compatible_roles: Vec<String>,
    behavior_kind: String,
    telegraph: String,
    counterplay: String,
    difficulty_cost_micros: u64,
    epoch_affinity: u8,
}

impl EnemyBehaviorDefinition {
    #[allow(clippy::too_many_arguments)]
    #[must_use]
    pub(crate) fn from_authored_record(
        id: String,
        dungeon_slots: Vec<u8>,
        compatible_roles: Vec<String>,
        behavior_kind: String,
        telegraph: String,
        counterplay: String,
        difficulty_cost_micros: u64,
        epoch_affinity: u8,
    ) -> Self {
        Self {
            id,
            dungeon_slots,
            compatible_roles,
            behavior_kind,
            telegraph,
            counterplay,
            difficulty_cost_micros,
            epoch_affinity,
        }
    }

    #[must_use]
    pub fn id(&self) -> &str {
        &self.id
    }

    #[must_use]
    pub fn behavior_kind(&self) -> &str {
        &self.behavior_kind
    }

    #[must_use]
    pub fn telegraph(&self) -> &str {
        &self.telegraph
    }

    #[must_use]
    pub fn counterplay(&self) -> &str {
        &self.counterplay
    }

    #[must_use]
    pub const fn difficulty_cost_micros(&self) -> u64 {
        self.difficulty_cost_micros
    }

    #[must_use]
    pub const fn epoch_affinity(&self) -> u8 {
        self.epoch_affinity
    }

    #[must_use]
    pub fn supports(&self, dungeon_slot: u8, role: &str) -> bool {
        self.dungeon_slots.contains(&dungeon_slot)
            && self
                .compatible_roles
                .iter()
                .any(|candidate| candidate == role)
    }

    #[must_use]
    pub fn has_required_fields(&self) -> bool {
        !self.dungeon_slots.is_empty()
            && !self.compatible_roles.is_empty()
            && !self.behavior_kind.trim().is_empty()
            && !self.telegraph.trim().is_empty()
            && !self.counterplay.trim().is_empty()
            && self.difficulty_cost_micros > 0
            && (1..=12).contains(&self.epoch_affinity)
    }
}
