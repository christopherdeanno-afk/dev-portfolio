//! Contract for the first simple enemy patrol/anchor AI behavior.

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

const CHASE_RANGE_TILES: i32 = 8;

#[test]
fn generated_floor_one_actors_patrol_when_player_is_out_of_range() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x32; 32]);
    let dungeon_slot = 1;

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
    let world = preview
        .into_runtime_world_with_floor_one_encounter(encounter)
        .expect("matched encounter attaches")
        .with_floor_one_population(population)
        .expect("matched population attaches");

    let mut first_session = GeneratedExpeditionSession::new(world.clone()).expect("session starts");
    let mut second_session = GeneratedExpeditionSession::new(world).expect("session starts");

    walk_to_floor_one(&mut first_session);
    walk_to_floor_one(&mut second_session);

    assert_eq!(
        first_session.snapshot().phase(),
        ExpeditionSessionPhase::ExploringDungeonFloorOne
    );

    // Hold still at the Floor 1 entrance for a couple of ticks. The first
    // Floor 1 tick is far enough from the actors that each one gets an
    // out-of-range AI update and, if it has a valid adjacent patrol tile,
    // moves one step.
    for _ in 0..2 {
        first_session.advance(ActionState::default()).expect("tick");
        second_session
            .advance(ActionState::default())
            .expect("tick");
    }

    let first_snapshot = first_session.snapshot();
    let second_snapshot = second_session.snapshot();

    // Both sessions must remain identical because patrol is deterministic.
    assert_eq!(
        first_snapshot
            .active_floor_actors()
            .into_iter()
            .map(|a| (a.placement_index(), a.tile()))
            .collect::<Vec<_>>(),
        second_snapshot
            .active_floor_actors()
            .into_iter()
            .map(|a| (a.placement_index(), a.tile()))
            .collect::<Vec<_>>()
    );

    let population = first_snapshot
        .active_floor_population()
        .expect("Floor 1 has a population");
    let player_tile = first_snapshot.player_tile().expect("player has tile");

    let mut moved_far_actor = None;
    for actor in first_snapshot.active_floor_actors() {
        let distance =
            (player_tile.x() - actor.tile().x()).abs() + (player_tile.y() - actor.tile().y()).abs();
        if distance <= CHASE_RANGE_TILES {
            continue;
        }

        let placement = population
            .placements()
            .iter()
            .find(|p| p.placement_index() == actor.placement_index())
            .expect("actor placement index is valid");
        let placement_tile = placement.tile();

        if actor.tile() == placement_tile {
            continue;
        }

        // A patrol step is exactly one cardinal tile from the anchor.
        let delta = (
            (actor.tile().x() - placement_tile.x()).abs(),
            (actor.tile().y() - placement_tile.y()).abs(),
        );
        assert!(
            (delta.0 + delta.1) == 1 && delta.0 <= 1 && delta.1 <= 1,
            "patrol must be a one-cardinal-tile step from the anchor, got {delta:?}"
        );

        moved_far_actor = Some(actor.tile());
    }

    assert!(
        moved_far_actor.is_some(),
        "at least one actor far from the player should have performed a one-tile patrol step"
    );
}

fn walk_to_floor_one(session: &mut GeneratedExpeditionSession) {
    let snapshot = session.snapshot();
    let start = snapshot.player_tile().expect("player has tile");
    let objective = snapshot.objective();
    let tiles = snapshot.tiles();

    let path =
        walkable_path(tiles, start, objective, &BTreeSet::new()).expect("objective path exists");

    for pair in path.windows(2) {
        let action = action_toward(pair[0], pair[1]);
        for _ in 0..16 {
            session
                .advance(ActionState::from_held([action]))
                .expect("session tick succeeds");
            if session.snapshot().player_tile() == Some(pair[1]) {
                break;
            }
        }
        if session.snapshot().phase() == ExpeditionSessionPhase::ExploringDungeonFloorOne {
            return;
        }
    }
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
        if tile.x() < 0
            || tile.y() < 0
            || tile.x() >= tiles.width_tiles()
            || tile.y() >= tiles.height_tiles()
        {
            continue;
        }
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
