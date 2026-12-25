//! Small persistent inventory for authored expedition rewards.
//!
//! The first inventory slice intentionally holds one deterministic item. It
//! carries the authored definition identity and display metadata across a run
//! without pretending to be a complete equipment or stacking system.

use crate::generation::dungeons::encounters::GeneratedEncounterLoot;

#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub(crate) struct ExpeditionInventory {
    item_definition_id: Option<String>,
    category: Option<String>,
    rarity_ref: Option<String>,
}

impl ExpeditionInventory {
    pub(crate) fn collect(&mut self, loot: &GeneratedEncounterLoot) {
        if self.item_definition_id.is_some() {
            return;
        }
        self.item_definition_id = Some(loot.item_definition_id().to_owned());
        self.category = Some(loot.category().to_owned());
        self.rarity_ref = Some(loot.rarity_ref().to_owned());
    }

    pub(crate) fn from_parts(
        item_definition_id: Option<String>,
        category: Option<String>,
        rarity_ref: Option<String>,
    ) -> Option<Self> {
        match (item_definition_id, category, rarity_ref) {
            (Some(item_definition_id), Some(category), Some(rarity_ref)) => Some(Self {
                item_definition_id: Some(item_definition_id),
                category: Some(category),
                rarity_ref: Some(rarity_ref),
            }),
            (None, None, None) => Some(Self::default()),
            _ => None,
        }
    }

    pub(crate) fn item_definition_id(&self) -> Option<&str> {
        self.item_definition_id.as_deref()
    }

    pub(crate) fn category(&self) -> Option<&str> {
        self.category.as_deref()
    }

    pub(crate) fn rarity_ref(&self) -> Option<&str> {
        self.rarity_ref.as_deref()
    }

    /// Consumes the carried reward only when its authored category explicitly
    /// identifies it as a consumable. Other item categories remain carried for
    /// the future equipment/use systems instead of receiving guessed effects.
    pub(crate) fn consume_if_usable(&mut self) -> bool {
        if self
            .category
            .as_deref()
            .is_some_and(|category| category.eq_ignore_ascii_case("consumable"))
        {
            self.item_definition_id = None;
            self.category = None;
            self.rarity_ref = None;
            true
        } else {
            false
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct ExpeditionInventorySnapshot<'a> {
    item_definition_id: Option<&'a str>,
    category: Option<&'a str>,
    rarity_ref: Option<&'a str>,
}

impl<'a> ExpeditionInventorySnapshot<'a> {
    #[must_use]
    pub const fn is_empty(self) -> bool {
        self.item_definition_id.is_none()
    }

    #[must_use]
    pub const fn item_definition_id(self) -> Option<&'a str> {
        self.item_definition_id
    }

    #[must_use]
    pub const fn category(self) -> Option<&'a str> {
        self.category
    }

    #[must_use]
    pub const fn rarity_ref(self) -> Option<&'a str> {
        self.rarity_ref
    }
}

impl<'a> From<&'a ExpeditionInventory> for ExpeditionInventorySnapshot<'a> {
    fn from(inventory: &'a ExpeditionInventory) -> Self {
        Self {
            item_definition_id: inventory.item_definition_id(),
            category: inventory.category(),
            rarity_ref: inventory.rarity_ref(),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::ExpeditionInventory;

    #[test]
    fn empty_inventory_roundtrips_as_no_item() {
        let inventory = ExpeditionInventory::from_parts(None, None, None).expect("valid empty");
        assert!(inventory.item_definition_id().is_none());
    }

    #[test]
    fn partial_inventory_is_rejected() {
        assert!(ExpeditionInventory::from_parts(Some("item".to_owned()), None, None).is_none());
    }

    #[test]
    fn only_consumable_rewards_can_be_used() {
        let mut inventory = ExpeditionInventory::from_parts(
            Some("item.consumable".to_owned()),
            Some("consumable".to_owned()),
            Some("rarity.common".to_owned()),
        )
        .expect("valid consumable");
        assert!(inventory.consume_if_usable());
        assert_eq!(inventory, ExpeditionInventory::default());

        let mut inventory = ExpeditionInventory::from_parts(
            Some("item.weapon".to_owned()),
            Some("weapon".to_owned()),
            Some("rarity.common".to_owned()),
        )
        .expect("valid weapon");
        assert!(!inventory.consume_if_usable());
        assert!(inventory.item_definition_id().is_some());
    }
}
