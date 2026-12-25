use procedural_snes_plus_game::{
    generation::{
        dungeons::encounters::{
            VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION, ValdothDungeonEncounterPlanGenerator,
            ValdothEncounterCatalog,
        },
        master_seed::MasterSeed,
        overworld::{ValdothExpeditionPreviewGenerator, ValdothPass08Catalog},
    },
    world::world_state::GeneratedWorldError,
};

#[test]
fn every_valdoth_slot_gets_a_reproducible_authored_floor_one_plan_and_world_handoff() {
    let content_catalog =
        ValdothPass08Catalog::load_development().expect("package manifest validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x21; 32]);

    assert_eq!(encounter_catalog.encounter_package_count(), 5_000);
    assert_eq!(encounter_catalog.enemy_archetype_count(), 2_500);
    assert_eq!(encounter_catalog.item_definition_count(), 3_000);

    for dungeon_slot in 1..=25 {
        let first = ValdothDungeonEncounterPlanGenerator
            .generate(&encounter_catalog, seed, dungeon_slot, 1)
            .expect("every authored dungeon has a Floor 1 plan");
        let second = ValdothDungeonEncounterPlanGenerator
            .generate(&encounter_catalog, seed, dungeon_slot, 1)
            .expect("same seed replays exactly");

        assert_eq!(first, second, "dungeon {dungeon_slot:02} plan drifted");
        assert_eq!(
            first.generator_version(),
            VALDOTH_DUNGEON_ENCOUNTER_PLAN_VERSION
        );
        assert_eq!(first.dungeon_slot(), dungeon_slot);
        assert_eq!(first.floor_number(), 1);
        assert!(!first.encounter_package_id().is_empty());
        assert!(!first.mechanic_refs().is_empty());
        assert!(!first.counterplay().is_empty());
        assert!(!first.fairness_rules().is_empty());
        assert!(!first.enemies().is_empty());
        assert!(
            first
                .enemies()
                .iter()
                .all(|enemy| !enemy.family_ref().is_empty()
                    && !enemy.archetype_id().is_empty()
                    && !enemy.role().is_empty()
                    && !enemy.behavior_refs().is_empty()
                    && !enemy.presentation_requirement_ids().is_empty())
        );
        assert!(!first.loot().item_definition_id().is_empty());
        assert!(!first.loot().presentation_requirement_ids().is_empty());

        let preview = ValdothExpeditionPreviewGenerator
            .generate(&content_catalog, seed, dungeon_slot)
            .expect("generated preview succeeds");
        let world = preview
            .into_runtime_world_with_floor_one_encounter(first.clone())
            .expect("matched authored plan crosses the world boundary");
        assert_eq!(world.floor_one_encounter(), Some(&first));
    }

    let plan_for_one = ValdothDungeonEncounterPlanGenerator
        .generate(&encounter_catalog, seed, 1, 1)
        .expect("dungeon one plan generates");
    let world_for_two = ValdothExpeditionPreviewGenerator
        .generate(&content_catalog, seed, 2)
        .expect("dungeon two preview generates")
        .into_runtime_world();
    assert_eq!(
        world_for_two.with_floor_one_encounter(plan_for_one),
        Err(GeneratedWorldError::EncounterDungeonMismatch {
            world_region_slot: 2,
            encounter_dungeon_slot: 1,
        })
    );

    let floor_two_plan = ValdothDungeonEncounterPlanGenerator
        .generate(&encounter_catalog, seed, 1, 2)
        .expect("dungeon one Floor 2 plan generates");
    let world_for_one = ValdothExpeditionPreviewGenerator
        .generate(&content_catalog, seed, 1)
        .expect("dungeon one preview generates")
        .into_runtime_world();
    assert_eq!(
        world_for_one.with_floor_one_encounter(floor_two_plan),
        Err(GeneratedWorldError::EncounterFloorMismatch {
            expected_floor: 1,
            encounter_floor: 2,
        })
    );
}
