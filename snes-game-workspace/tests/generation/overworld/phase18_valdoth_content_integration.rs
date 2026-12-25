//! Public content-package and generator coverage for Pass 18.

use procedural_snes_plus_game::generation::{
    master_seed::MasterSeed,
    overworld::{ValdothPass08Catalog, ValdothWorldSliceGenerator},
};

#[test]
fn each_valdoth_slot_composes_a_matched_cross_domain_slice() {
    let catalog = ValdothPass08Catalog::load_development().unwrap();
    let generator = ValdothWorldSliceGenerator;
    let seed = MasterSeed::from_bytes([0x18; 32]);

    assert_eq!(catalog.pass08_record_count(), 10_000);
    assert_eq!(catalog.region_count(), 25);
    assert_eq!(catalog.generic_audio_family_count(), 200);

    for slot in 1..=25 {
        let slice = generator.generate(&catalog, seed, slot).unwrap();
        let zero_padded_slot = format!("{slot:02}");

        assert_eq!(slice.region_slot, slot);
        assert_eq!(slice.town_slot, slot);
        assert_eq!(slice.wound_slot, slot);
        assert!(
            slice
                .historical_cause
                .id
                .starts_with(&format!("world.region.r{zero_padded_slot}.history."))
        );
        assert!(
            slice
                .rising_response
                .id
                .starts_with(&format!("world.region.r{zero_padded_slot}.rising."))
        );
        assert!(
            slice
                .visual_requirement
                .id
                .contains(&format!("wound.d{zero_padded_slot}."))
        );
        assert!(
            slice
                .audio_requirement
                .id
                .contains(&format!("wound.d{zero_padded_slot}."))
        );
        assert!(
            slice
                .audio_family
                .id
                .starts_with("presentation.audio.family.generic.")
        );
        assert!(
            slice
                .quest_consequence
                .id
                .starts_with(&format!("quest.town.t{zero_padded_slot}."))
        );
    }
}

#[test]
fn out_of_range_slots_are_rejected_before_composition() {
    let catalog = ValdothPass08Catalog::load_development().unwrap();
    let generator = ValdothWorldSliceGenerator;
    let seed = MasterSeed::from_bytes([0x18; 32]);

    assert!(generator.generate(&catalog, seed, 0).is_err());
    assert!(generator.generate(&catalog, seed, 26).is_err());
}
