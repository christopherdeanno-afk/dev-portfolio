//! Contract for the first generated-expedition runtime actor materialization.

use std::collections::{BTreeSet, VecDeque};

use procedural_snes_plus_game::{
    game::expedition_session::{ExpeditionSessionPhase, GeneratedExpeditionSession},
    generation::{
        dungeons::{
            encounter_population::ValdothFloorPopulationGenerator,
            encounters::{ValdothDungeonEncounterPlanGenerator, ValdothEncounterCatalog},
        },
        master_seed::MasterSeed,
        overworld::{ValdothExpeditionPreviewGenerator, ValdothPass08Catalog},
    },
    input::{ActionState, SemanticAction},
    world::{
        coordinates::TileCoord,
        tiles::{TileGrid, TileKind},
    },
};

#[test]
fn every_valdoth_floor_one_population_materializes_as_ordered_session_actors() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x26; 32]);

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
        let population = ValdothFloorPopulationGenerator
            .generate(
                seed,
                preview.dungeon().tiles(),
                preview.dungeon().entrance(),
                preview.dungeon().descent(),
                &encounter,
            )
            .expect("Floor 1 placements generate");
        let expected = population
            .placements()
            .iter()
            .map(|placement| {
                (
                    placement.placement_index(),
                    placement.tile(),
                    placement.enemy_family_ref().to_owned(),
                    placement.enemy_archetype_id().to_owned(),
                    placement.role().to_owned(),
                    placement.behavior_refs().to_vec(),
                    placement.presentation_requirement_ids().to_vec(),
                )
            })
            .collect::<Vec<_>>();
        let world = preview
            .into_runtime_world_with_floor_one_encounter(encounter)
            .expect("matched encounter attaches")
            .with_floor_one_population(population)
            .expect("matched population attaches");
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");
        let initial = session.snapshot();

        // Verify actors are not active in overworld
        assert_eq!(initial.phase(), ExpeditionSessionPhase::ExploringOverworld);
        assert!(
            initial.active_floor_actors().is_empty(),
            "dungeon {dungeon_slot:02} exposed actors before Floor 1"
        );

        // Verify Floor 1 actors are materialized with correct identity
        assert_actor_projection(
            dungeon_slot,
            initial.floor_one_actor_snapshots(),
            &expected,
            true,
        );

        // Walk to Floor 1 entrance (no AI on overworld)
        let entry = walk_to_overworld_objective(&mut session);
        assert!(entry.transitioned_to_dungeon());
        let floor_one = session.snapshot();
        assert_eq!(
            floor_one.phase(),
            ExpeditionSessionPhase::ExploringDungeonFloorOne
        );

        // Verify actors are now active and have correct identity
        // (AI may have moved them from initial positions, so don't check tiles)
        assert_actor_projection(
            dungeon_slot,
            floor_one.active_floor_actors(),
            &expected,
            false,
        );

        // Verify descent is statically reachable (static topology, ignoring transient actor positions)
        let descent_tile = floor_one.objective();
        let player_tile = floor_one.player_tile().expect("player has tile");
        let static_path = walkable_path(
            floor_one.tiles(),
            player_tile,
            descent_tile,
            &BTreeSet::new(), // Ignore actor positions - this tests static map topology
        );
        assert!(
            static_path.is_some(),
            "dungeon {dungeon_slot:02} descent at {descent_tile:?} is not statically reachable from {player_tile:?}"
        );

        // NOTE: Dynamic traversal with moving enemies is verified by Pass 29 integration test.
        // Phase 26 owns static generation; Pass 29 owns dynamic gameplay liveness.
    }
}

fn assert_actor_projection(
    dungeon_slot: u8,
    actors: Vec<
        procedural_snes_plus_game::game::expedition_session::GeneratedExpeditionActorSnapshot<'_>,
    >,
    expected: &[(
        u16,
        TileCoord,
        String,
        String,
        String,
        Vec<String>,
        Vec<String>,
    )],
    check_tiles: bool,
) {
    assert_eq!(
        actors.len(),
        expected.len(),
        "dungeon {dungeon_slot:02} actor count drifted"
    );
    for (actor, expected) in actors.into_iter().zip(expected.iter()) {
        assert_eq!(actor.id().value(), u32::from(expected.0));
        assert_eq!(actor.placement_index(), expected.0);
        if check_tiles {
            assert_eq!(actor.tile(), expected.1);
        }
        assert_eq!(actor.enemy_family_ref(), expected.2);
        assert_eq!(actor.enemy_archetype_id(), expected.3);
        assert_eq!(actor.role(), expected.4);
        assert_eq!(actor.behavior_refs(), expected.5.as_slice());
        assert_eq!(actor.presentation_requirement_ids(), expected.6.as_slice());
    }
}

fn walk_to_overworld_objective(
    session: &mut GeneratedExpeditionSession,
) -> procedural_snes_plus_game::game::expedition_session::ExpeditionAdvance {
    let initial_phase = session.snapshot().phase();
    assert_eq!(
        initial_phase,
        ExpeditionSessionPhase::ExploringOverworld,
        "must start in overworld"
    );

    // Static BFS pathfinding for overworld (no AI active)
    let snapshot = session.snapshot();
    let start = snapshot.player_tile().expect("player has tile");
    let blocked_actor_tiles = snapshot
        .active_floor_actors()
        .into_iter()
        .map(|actor| actor.tile())
        .collect::<BTreeSet<_>>();

    let path = walkable_path(
        snapshot.tiles(),
        start,
        snapshot.objective(),
        &blocked_actor_tiles,
    )
    .unwrap_or_else(|| {
        panic!(
            "no player-clearance path from {:?} to {:?}",
            start,
            snapshot.objective(),
        )
    });

    for pair in path.windows(2) {
        let action = action_toward(pair[0], pair[1]);
        for _ in 0..16 {
            let outcome = session
                .advance(ActionState::from_held([action]))
                .expect("tick");
            if session.snapshot().phase() != initial_phase {
                return outcome;
            }
            if session.snapshot().player_tile() == Some(pair[1]) {
                break;
            }
        }
    }

    let outcome = session
        .advance(ActionState::default())
        .expect("objective resolution");
    assert_ne!(
        session.snapshot().phase(),
        initial_phase,
        "objective must resolve"
    );
    outcome
}

fn action_toward(from: TileCoord, to: TileCoord) -> SemanticAction {
    match (to.x() - from.x(), to.y() - from.y()) {
        (0, -1) => SemanticAction::MoveUp,
        (0, 1) => SemanticAction::MoveDown,
        (-1, 0) => SemanticAction::MoveLeft,
        (1, 0) => SemanticAction::MoveRight,
        delta => panic!("path must move cardinally, got {delta:?}"),
    }
}

fn walkable_path(
    tiles: &TileGrid,
    start: TileCoord,
    goal: TileCoord,
    blocked_actor_tiles: &BTreeSet<TileCoord>,
) -> Option<Vec<TileCoord>> {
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
            if blocked_actor_tiles.contains(&next) || !has_player_clearance(tiles, next) {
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
