//! Deterministic bounded health and damage immunity.

/// Read-only health data suitable for a gameplay snapshot. It has no renderer,
/// device, save, or content dependency.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct HealthSnapshot {
    current: u8,
    maximum: u8,
    invulnerability_ticks: u16,
}

impl HealthSnapshot {
    #[must_use]
    pub const fn current(self) -> u8 {
        self.current
    }

    #[must_use]
    pub const fn maximum(self) -> u8 {
        self.maximum
    }

    #[must_use]
    pub const fn invulnerability_ticks(self) -> u16 {
        self.invulnerability_ticks
    }

    #[must_use]
    pub const fn is_alive(self) -> bool {
        self.current != 0
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum DamageOutcome {
    Applied { remaining: u8 },
    IgnoredZero,
    IgnoredInvulnerable,
    AlreadyDefeated,
}

/// Health uses explicit integer values and local-tick immunity, so repeated
/// overlap checks cannot accidentally become frame-rate-dependent damage.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) struct Health {
    current: u8,
    maximum: u8,
    invulnerability_ticks: u16,
}

impl Health {
    #[must_use]
    pub(crate) const fn new(maximum: u8) -> Option<Self> {
        if maximum == 0 {
            return None;
        }
        Some(Self {
            current: maximum,
            maximum,
            invulnerability_ticks: 0,
        })
    }

    #[must_use]
    pub(crate) const fn is_alive(self) -> bool {
        self.current != 0
    }

    pub(crate) fn advance_tick(&mut self) {
        self.invulnerability_ticks = self.invulnerability_ticks.saturating_sub(1);
    }

    pub(crate) fn receive_damage(&mut self, amount: u8, immunity_ticks: u16) -> DamageOutcome {
        if amount == 0 {
            return DamageOutcome::IgnoredZero;
        }
        if !self.is_alive() {
            return DamageOutcome::AlreadyDefeated;
        }
        if self.invulnerability_ticks != 0 {
            return DamageOutcome::IgnoredInvulnerable;
        }

        self.current = self.current.saturating_sub(amount);
        self.invulnerability_ticks = immunity_ticks;
        DamageOutcome::Applied {
            remaining: self.current,
        }
    }

    #[must_use]
    pub(crate) const fn snapshot(self) -> HealthSnapshot {
        HealthSnapshot {
            current: self.current,
            maximum: self.maximum,
            invulnerability_ticks: self.invulnerability_ticks,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn damage_has_explicit_immunity_and_defeat_rules() {
        let mut health = Health::new(2).unwrap();

        assert_eq!(
            health.receive_damage(1, 3),
            DamageOutcome::Applied { remaining: 1 }
        );
        assert_eq!(
            health.receive_damage(1, 3),
            DamageOutcome::IgnoredInvulnerable
        );
        health.advance_tick();
        health.advance_tick();
        health.advance_tick();
        assert_eq!(
            health.receive_damage(1, 0),
            DamageOutcome::Applied { remaining: 0 }
        );
        assert_eq!(health.receive_damage(1, 0), DamageOutcome::AlreadyDefeated);
    }
}
