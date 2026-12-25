//! Contract coverage for the first linked generated-world/dungeon inspection artifact.

use procedural_snes_plus_game::generation::{
    dungeons::{FIRST_FLOOR_HEIGHT_TILES, FIRST_FLOOR_WIDTH_TILES},
    master_seed::MasterSeed,
    overworld::{
        OVERWORLD_PREVIEW_HEIGHT_TILES, OVERWORLD_PREVIEW_WIDTH_TILES,
        ValdothExpeditionPreviewGenerator, ValdothPass08Catalog,
    },
};

#[test]
fn every_valdoth_slot_produces_a_linked_reproducible_route_and_first_floor() {
    let catalog = ValdothPass08Catalog::load_development().expect("catalog validates");
    let generator = ValdothExpeditionPreviewGenerator::default();
    let seed = MasterSeed::from_bytes([0x19; 32]);

    for slot in 1..=25 {
        let preview = generator
            .generate(&catalog, seed, slot)
            .expect("complete Valdoth slot generates");

        assert_eq!(preview.semantic_slice().region_slot, slot);
        assert_eq!(preview.semantic_slice().town_slot, slot);
        assert_eq!(preview.semantic_slice().wound_slot, slot);
        assert_eq!(preview.overworld().region_slot(), slot);
        assert_eq!(preview.overworld().town_slot(), slot);
        assert_eq!(preview.overworld().dungeon_slot(), slot);
        assert_eq!(
            preview.overworld().tiles().width_tiles(),
            OVERWORLD_PREVIEW_WIDTH_TILES
        );
        assert_eq!(
            preview.overworld().tiles().height_tiles(),
            OVERWORLD_PREVIEW_HEIGHT_TILES
        );
        assert!(preview.overworld().has_walkable_route());
        assert_eq!(preview.dungeon().region_slot(), slot);
        assert_eq!(preview.dungeon().floor_number(), 1);
        assert_eq!(
            preview.dungeon().tiles().width_tiles(),
            FIRST_FLOOR_WIDTH_TILES
        );
        assert_eq!(
            preview.dungeon().tiles().height_tiles(),
            FIRST_FLOOR_HEIGHT_TILES
        );
        assert!(preview.dungeon().has_walkable_path());
        assert_eq!(
            preview.dungeon().visual_requirement_id(),
            preview.semantic_slice().visual_requirement.id
        );
    }

    let first = generator
        .generate(&catalog, seed, 1)
        .expect("first preview");
    let second = generator.generate(&catalog, seed, 1).expect("same preview");
    assert_eq!(first, second);
}

#[test]
fn out_of_range_slots_are_rejected_before_a_preview_is_created() {
    let catalog = ValdothPass08Catalog::load_development().expect("catalog validates");

    assert!(
        ValdothExpeditionPreviewGenerator::default()
            .generate(&catalog, MasterSeed::from_bytes([0x19; 32]), 0)
            .is_err()
    );
}
