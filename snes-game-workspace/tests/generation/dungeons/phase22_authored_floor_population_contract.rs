use std::collections::{BTreeSet, VecDeque};

use procedural_snes_plus_game::{
    generation::{
        dungeons::{
            encounter_population::{
                VALDOTH_FLOOR_POPULATION_VERSION, ValdothFloorPopulationError,
                ValdothFloorPopulationGenerator,
            },
            encounters::{ValdothDungeonEncounterPlanGenerator, ValdothEncounterCatalog},
        },
        master_seed::MasterSeed,
        overworld::{ValdothExpeditionPreviewGenerator, ValdothPass08Catalog},
    },
    world::{
        coordinates::TileCoord,
        tiles::{TileGrid, TileKind},
        world_state::GeneratedWorldError,
    },
};

#[test]
fn every_valdoth_floor_one_plan_gets_reproducible_reserved_reachable_population() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x22; 32]);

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
        let first = ValdothFloorPopulationGenerator
            .generate(
                seed,
                preview.dungeon().tiles(),
                preview.dungeon().entrance(),
                preview.dungeon().descent(),
                &encounter,
            )
            .expect("Floor 1 placements generate");
        let second = ValdothFloorPopulationGenerator
            .generate(
                seed,
                preview.dungeon().tiles(),
                preview.dungeon().entrance(),
                preview.dungeon().descent(),
                &encounter,
            )
            .expect("same seed replays exactly");

        assert_eq!(
            first, second,
            "dungeon {dungeon_slot:02} population drifted"
        );
        assert_eq!(first.generator_version(), VALDOTH_FLOOR_POPULATION_VERSION);
        assert_eq!(first.dungeon_slot(), dungeon_slot);
        assert_eq!(first.floor_number(), 1);
        assert_eq!(
            first.encounter_package_id(),
            encounter.encounter_package_id()
        );
        assert_eq!(first.placements().len(), encounter.enemies().len());

        let placement_tiles = first
            .placements()
            .iter()
            .map(|placement| placement.tile())
            .collect::<BTreeSet<_>>();
        let reserved_route = walkable_path(
            preview.dungeon().tiles(),
            preview.dungeon().entrance(),
            preview.dungeon().descent(),
        )
        .expect("generated floor retains a player-clearance route")
        .into_iter()
        .collect::<BTreeSet<_>>();
        assert_eq!(placement_tiles.len(), first.placements().len());
        for (index, placement) in first.placements().iter().enumerate() {
            assert_eq!(placement.placement_index(), (index + 1) as u16);
            assert_eq!(
                preview.dungeon().tiles().tile_kind(placement.tile()),
                Some(TileKind::Floor)
            );
            assert!(
                manhattan_distance(placement.tile(), preview.dungeon().entrance()) >= 6,
                "dungeon {dungeon_slot:02} placement crowded the entry"
            );
            assert!(
                manhattan_distance(placement.tile(), preview.dungeon().descent()) >= 6,
                "dungeon {dungeon_slot:02} placement crowded the descent"
            );
            assert!(
                !reserved_route.contains(&placement.tile()),
                "dungeon {dungeon_slot:02} placement occupied the reserved entrance-to-descent route"
            );
            assert!(!placement.enemy_family_ref().is_empty());
            assert!(!placement.enemy_archetype_id().is_empty());
            assert!(!placement.role().is_empty());
            assert!(!placement.behavior_refs().is_empty());
            assert!(!placement.presentation_requirement_ids().is_empty());
        }

        let world = preview
            .into_runtime_world_with_floor_one_encounter(encounter)
            .expect("matched plan attaches")
            .with_floor_one_population(first.clone())
            .expect("matched population attaches");
        assert_eq!(world.floor_one_population(), Some(&first));
    }
}

#[test]
fn population_requires_a_matched_plan_and_reports_insufficient_floor_space() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x22; 32]);
    let preview = ValdothExpeditionPreviewGenerator
        .generate(&content_catalog, seed, 1)
        .expect("preview generates");
    let encounter = ValdothDungeonEncounterPlanGenerator
        .generate(&encounter_catalog, seed, 1, 1)
        .expect("Floor 1 plan generates");
    let population = ValdothFloorPopulationGenerator
        .generate(
            seed,
            preview.dungeon().tiles(),
            preview.dungeon().entrance(),
            preview.dungeon().descent(),
            &encounter,
        )
        .expect("population generates");

    let world_without_plan = ValdothExpeditionPreviewGenerator
        .generate(&content_catalog, seed, 1)
        .expect("preview generates")
        .into_runtime_world();
    assert_eq!(
        world_without_plan.with_floor_one_population(population.clone()),
        Err(GeneratedWorldError::PopulationRequiresEncounterPlan)
    );

    let mismatched_world = ValdothExpeditionPreviewGenerator
        .generate(&content_catalog, seed, 2)
        .expect("second preview generates")
        .into_runtime_world_with_floor_one_encounter(
            ValdothDungeonEncounterPlanGenerator
                .generate(&encounter_catalog, seed, 2, 1)
                .expect("second plan generates"),
        )
        .expect("second plan attaches");
    assert_eq!(
        mismatched_world.with_floor_one_population(population),
        Err(GeneratedWorldError::PopulationDungeonMismatch {
            world_region_slot: 2,
            population_dungeon_slot: 1,
        })
    );

    let small_grid = TileGrid::filled(3, 3, TileKind::Floor).expect("small floor grid");
    let insufficient = ValdothFloorPopulationGenerator.generate(
        seed,
        &small_grid,
        TileCoord::new(1, 1),
        TileCoord::new(1, 1),
        &encounter,
    );
    assert!(matches!(
        insufficient,
        Err(
            ValdothFloorPopulationError::InsufficientEligibleTiles { .. }
                | ValdothFloorPopulationError::AnchorPathMissing { .. }
        )
    ));
}

fn manhattan_distance(left: TileCoord, right: TileCoord) -> u64 {
    i64::from(left.x()).abs_diff(i64::from(right.x()))
        + i64::from(left.y()).abs_diff(i64::from(right.y()))
}

fn walkable_path(tiles: &TileGrid, start: TileCoord, goal: TileCoord) -> Option<Vec<TileCoord>> {
    let width = tiles.width_tiles() as usize;
    let mut visited = vec![false; width * tiles.height_tiles() as usize];
    let mut parent = vec![None; visited.len()];
    let mut frontier = VecDeque::from([start]);
    while let Some(tile) = frontier.pop_front() {
        let index = tile.y() as usize * width + tile.x() as usize;
        if visited[index] {
            continue;
        }
        visited[index] = true;
        if tile == goal {
            let mut path = vec![goal];
            let mut current = goal;
            while current != start {
                current = parent[current.y() as usize * width + current.x() as usize]?;
                path.push(current);
            }
            path.reverse();
            return Some(path);
        }
        for (delta_x, delta_y) in [(1, 0), (0, 1), (-1, 0), (0, -1)] {
            let next = TileCoord::new(tile.x() + delta_x, tile.y() + delta_y);
            if !has_player_clearance(tiles, next) {
                continue;
            }
            let next_index = next.y() as usize * width + next.x() as usize;
            if parent[next_index].is_none() && next != start {
                parent[next_index] = Some(tile);
            }
            frontier.push_back(next);
        }
    }
    None
}

fn has_player_clearance(tiles: &TileGrid, tile: TileCoord) -> bool {
    (-1..=1).all(|offset_y| {
        (-1..=1).all(|offset_x| {
            tiles.tile_kind(TileCoord::new(tile.x() + offset_x, tile.y() + offset_y))
                == Some(TileKind::Floor)
        })
    })
}
