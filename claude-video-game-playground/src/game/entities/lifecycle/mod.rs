//! Deterministic active-actor ownership for the local fixture.

use super::core::LocalEntityId;

/// Allocation failure for the bounded local actor registry.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum LocalEntityLifecycleError {
    IdExhausted,
}

/// One active actor and its session-local identity.
#[derive(Clone, Debug, Eq, PartialEq)]
pub(crate) struct LocalEntity<T> {
    id: LocalEntityId,
    payload: T,
}

impl<T> LocalEntity<T> {
    #[must_use]
    pub(crate) const fn new(id: LocalEntityId, payload: T) -> Self {
        Self { id, payload }
    }

    #[must_use]
    pub(crate) const fn id(&self) -> LocalEntityId {
        self.id
    }

    #[must_use]
    pub(crate) const fn payload(&self) -> &T {
        &self.payload
    }
}

/// Ordered active actors for one deterministic local game session.
///
/// Spawn order defines iteration order. Removing an actor preserves the order
/// of every survivor; identities remain unavailable after removal and are not
/// reused until the whole `LocalEntityRoster` is dropped. This bounded vector
/// is intentionally not a general ECS or a persisted entity container.
#[derive(Clone, Debug, Eq, PartialEq)]
pub(crate) struct LocalEntityRoster<T> {
    next_id: u32,
    active: Vec<LocalEntity<T>>,
}

impl<T> LocalEntityRoster<T> {
    #[must_use]
    pub(crate) const fn new() -> Self {
        Self {
            next_id: 1,
            active: Vec::new(),
        }
    }

    /// Reconstitutes a roster from a saved active list. The next identifier is
    /// set to `max(actor id) + 1`, or `1` if the list is empty.
    #[must_use]
    pub(crate) fn reconstruct(active: Vec<LocalEntity<T>>) -> Self {
        let next_id = active
            .iter()
            .map(|entity| entity.id().value())
            .max()
            .unwrap_or(0)
            .saturating_add(1)
            .max(1);
        Self { next_id, active }
    }

    pub(crate) fn spawn(&mut self, payload: T) -> Result<LocalEntityId, LocalEntityLifecycleError> {
        let id =
            LocalEntityId::from_raw(self.next_id).ok_or(LocalEntityLifecycleError::IdExhausted)?;
        self.next_id = self.next_id.checked_add(1).unwrap_or(0);
        self.active.push(LocalEntity { id, payload });
        Ok(id)
    }

    #[must_use]
    pub(crate) fn iter(&self) -> impl ExactSizeIterator<Item = &LocalEntity<T>> {
        self.active.iter()
    }

    pub(crate) fn get_mut(&mut self, id: LocalEntityId) -> Option<&mut T> {
        self.active
            .iter_mut()
            .find(|entity| entity.id == id)
            .map(|entity| &mut entity.payload)
    }

    pub(crate) fn despawn(&mut self, id: LocalEntityId) -> Option<T> {
        let index = self.active.iter().position(|entity| entity.id == id)?;
        Some(self.active.remove(index).payload)
    }

    /// Removes all active actors without rewinding the session-local allocator.
    pub(crate) fn clear(&mut self) {
        self.active.clear();
    }
}

impl<T> Default for LocalEntityRoster<T> {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn spawn_order_is_stable_and_despawned_ids_are_not_reused() {
        let mut roster = LocalEntityRoster::new();
        let first = roster.spawn("first").unwrap();
        let second = roster.spawn("second").unwrap();
        assert_eq!(
            roster.iter().map(LocalEntity::id).collect::<Vec<_>>(),
            vec![first, second]
        );

        assert_eq!(roster.despawn(first), Some("first"));
        let third = roster.spawn("third").unwrap();
        assert_eq!(third.value(), second.value() + 1);
        assert_eq!(
            roster
                .iter()
                .map(|entity| (entity.id(), *entity.payload()))
                .collect::<Vec<_>>(),
            vec![(second, "second"), (third, "third")]
        );
    }

    #[test]
    fn clear_removes_active_actors_without_rewinding_identity_allocation() {
        let mut roster = LocalEntityRoster::new();
        let first = roster.spawn(1_u8).unwrap();
        roster.clear();
        let second = roster.spawn(2_u8).unwrap();

        assert_eq!(roster.iter().count(), 1);
        assert!(second > first);
    }
}
