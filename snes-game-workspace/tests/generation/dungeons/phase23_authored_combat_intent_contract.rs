use procedural_snes_plus_game::{
    generation::{
        dungeons::encounters::{
            ValdothDungeonEncounterPlanGenerator, ValdothEncounterCatalog,
            combat_intent::{
                VALDOTH_DUNGEON_COMBAT_INTENT_VERSION, ValdothDungeonCombatIntentGenerator,
            },
        },
        master_seed::MasterSeed,
        overworld::{ValdothExpeditionPreviewGenerator, ValdothPass08Catalog},
    },
    world::world_state::GeneratedWorldError,
};

#[test]
fn every_valdoth_floor_one_plan_gets_reproducible_authored_combat_intent() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    assert_eq!(encounter_catalog.enemy_behavior_count(), 1_500);
    assert_eq!(encounter_catalog.difficulty_profile_count(), 250);
    let seed = MasterSeed::from_bytes([0x23; 32]);

    for dungeon_slot in 1..=25 {
        let preview = ValdothExpeditionPreviewGenerator
            .generate(&content_catalog, seed, dungeon_slot)
            .expect("preview generates");
        let encounter = ValdothDungeonEncounterPlanGenerator
            .generate(
                &encounter_catalog,
                seed,
                dungeon_slot,
                preview.dungeon().floor_number(),
            )
            .expect("Floor 1 plan generates");
        let first = ValdothDungeonCombatIntentGenerator
            .generate(&encounter_catalog, seed, &encounter)
            .expect("Floor 1 combat intent generates");
        let second = ValdothDungeonCombatIntentGenerator
            .generate(&encounter_catalog, seed, &encounter)
            .expect("same seed and plan replay exactly");

        assert_eq!(first, second, "dungeon {dungeon_slot:02} intent drifted");
        assert_eq!(
            first.generator_version(),
            VALDOTH_DUNGEON_COMBAT_INTENT_VERSION
        );
        assert_eq!(first.dungeon_slot(), dungeon_slot);
        assert_eq!(first.floor_number(), 1);
        assert_eq!(
            first.encounter_package_id(),
            encounter.encounter_package_id()
        );
        assert_eq!(first.difficulty().epoch(), 1);
        assert!(first.difficulty().budget_micros() > 0);
        assert!(!first.difficulty().profile_id().is_empty());
        assert!(!first.difficulty().pressure_tags().is_empty());
        assert!(!first.difficulty().design_note().is_empty());
        assert_eq!(first.enemies().len(), encounter.enemies().len());
        for enemy in first.enemies() {
            assert!(!enemy.enemy_archetype_id().is_empty());
            assert!(!enemy.role().is_empty());
            assert!(!enemy.behaviors().is_empty());
            for behavior in enemy.behaviors() {
                assert!(!behavior.behavior_id().is_empty());
                assert!(!behavior.behavior_kind().is_empty());
                assert!(!behavior.telegraph().is_empty());
                assert!(!behavior.counterplay().is_empty());
                assert!(behavior.difficulty_cost_micros() > 0);
                assert!((1..=12).contains(&behavior.epoch_affinity()));
            }
        }

        let world = preview
            .into_runtime_world_with_floor_one_encounter(encounter)
            .expect("matched plan attaches")
            .with_floor_one_combat_intent(first.clone())
            .expect("matched combat intent attaches");
        assert_eq!(world.floor_one_combat_intent(), Some(&first));
    }
}

#[test]
fn combat_intent_requires_and_matches_its_authored_floor_one_plan() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x23; 32]);
    let first_preview = ValdothExpeditionPreviewGenerator
        .generate(&content_catalog, seed, 1)
        .expect("first preview generates");
    let first_encounter = ValdothDungeonEncounterPlanGenerator
        .generate(&encounter_catalog, seed, 1, 1)
        .expect("first plan generates");
    let first_intent = ValdothDungeonCombatIntentGenerator
        .generate(&encounter_catalog, seed, &first_encounter)
        .expect("first combat intent generates");

    assert_eq!(
        first_preview
            .clone()
            .into_runtime_world()
            .with_floor_one_combat_intent(first_intent.clone()),
        Err(GeneratedWorldError::CombatIntentRequiresEncounterPlan)
    );
    assert_eq!(
        first_preview
            .into_runtime_world_with_floor_one_encounter(first_encounter.clone())
            .expect("first plan attaches")
            .with_floor_one_encounter(first_encounter.clone()),
        Err(GeneratedWorldError::FloorOneEncounterAlreadyAttached)
    );

    let second_preview = ValdothExpeditionPreviewGenerator
        .generate(&content_catalog, seed, 2)
        .expect("second preview generates");
    let second_encounter = ValdothDungeonEncounterPlanGenerator
        .generate(&encounter_catalog, seed, 2, 1)
        .expect("second plan generates");
    assert_eq!(
        second_preview
            .into_runtime_world_with_floor_one_encounter(second_encounter)
            .expect("second plan attaches")
            .with_floor_one_combat_intent(first_intent),
        Err(GeneratedWorldError::CombatIntentDungeonMismatch {
            world_region_slot: 2,
            combat_intent_dungeon_slot: 1,
        })
    );
}
