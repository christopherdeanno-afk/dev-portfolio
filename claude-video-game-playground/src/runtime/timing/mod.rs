//! Fixed-tick constants. Host time is intentionally absent from this Phase 1 API.

pub const SIMULATION_HZ: u32 = 60;
pub const MAX_INTERACTIVE_CATCHUP_TICKS: u32 = 5;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn timing_contract_constants_are_explicit() {
        assert_eq!(SIMULATION_HZ, 60);
        assert_eq!(MAX_INTERACTIVE_CATCHUP_TICKS, 5);
    }
}
