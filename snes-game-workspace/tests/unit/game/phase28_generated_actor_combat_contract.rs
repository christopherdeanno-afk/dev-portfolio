//! Contract for the first bounded generated-expedition actor combat slice.

use std::collections::{BTreeSet, VecDeque};

use procedural_snes_plus_game::{
    game::expedition_session::{
        ExpeditionSessionPhase, GeneratedExpeditionActorSnapshot, GeneratedExpeditionSession,
    },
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
fn generated_floor_one_actor_health_and_contact_damage_are_session_local() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x28; 32]);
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
    let mut session = GeneratedExpeditionSession::new(world).expect("session starts");

    let entry = walk_to_current_objective(&mut session);
    assert!(entry.transitioned_to_dungeon());
    assert_eq!(
        session.snapshot().phase(),
        ExpeditionSessionPhase::ExploringDungeonFloorOne
    );
    assert_eq!(session.snapshot().player_health().current(), 4);

    let floor_snapshot = session.snapshot();
    let actors = floor_snapshot.active_floor_actors();
    assert!(!actors.is_empty());
    for actor in &actors {
        assert!(actor.health().is_alive());
        assert_eq!(actor.health().current(), actor.health().maximum());
        assert_eq!(actor.health().maximum(), 1);
    }

    let start = floor_snapshot
        .player_tile()
        .expect("generated player collision footprint fits a tile coordinate");
    let (attack_path, face_action) = attack_route(floor_snapshot.tiles(), start, &actors)
        .expect("at least one generated actor has a reachable attack position");
    follow_path(&mut session, &attack_path);
    let starting_count = session.snapshot().active_floor_actors().len();
    let starting_health = session.snapshot().player_health();
    for _ in 0..80 {
        session
            .advance(ActionState::from_held([face_action]))
            .expect("bounded approach/contact tick succeeds");
        if session.snapshot().player_health().current() < starting_health.current() {
            break;
        }
    }

    let after = session.snapshot();
    assert_eq!(
        after.phase(),
        ExpeditionSessionPhase::ExploringDungeonFloorOne
    );
    assert!(after.player_health().is_alive());
    assert!(after.player_health().current() < starting_health.current());
    assert!(after.player_health().invulnerability_ticks() > 0);
    assert_eq!(after.active_floor_actors().len(), starting_count);
}

fn walk_to_current_objective(
    session: &mut GeneratedExpeditionSession,
) -> procedural_snes_plus_game::game::expedition_session::ExpeditionAdvance {
    let snapshot = session.snapshot();
    let start = snapshot
        .player_tile()
        .expect("generated player collision footprint fits a tile coordinate");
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
    .expect("objective path exists");
    let phase = snapshot.phase();
    for pair in path.windows(2) {
        let action = ActionState::from_held([action_toward(pair[0], pair[1])]);
        for _ in 0..16 {
            let outcome = session.advance(action).expect("session tick succeeds");
            if session.snapshot().phase() != phase {
                return outcome;
            }
            if session.snapshot().player_tile() == Some(pair[1]) {
                break;
            }
        }
    }
    session
        .advance(ActionState::default())
        .expect("objective-resolution tick succeeds")
}

fn attack_route(
    tiles: &TileGrid,
    start: TileCoord,
    actors: &[GeneratedExpeditionActorSnapshot<'_>],
) -> Option<(Vec<TileCoord>, SemanticAction)> {
    let blocked_actor_tiles = actors
        .iter()
        .map(|actor| actor.tile())
        .collect::<BTreeSet<_>>();
    for actor in actors {
        for (delta_x, delta_y, face_action) in [
            (-1, 0, SemanticAction::MoveRight),
            (1, 0, SemanticAction::MoveLeft),
            (0, -1, SemanticAction::MoveDown),
            (0, 1, SemanticAction::MoveUp),
        ] {
            let candidate = TileCoord::new(actor.tile().x() + delta_x, actor.tile().y() + delta_y);
            if blocked_actor_tiles.contains(&candidate) || !has_player_clearance(tiles, candidate) {
                continue;
            }
            let Some(path) = walkable_path(tiles, start, candidate, &blocked_actor_tiles) else {
                continue;
            };
            return Some((path, face_action));
        }
    }
    None
}

fn follow_path(session: &mut GeneratedExpeditionSession, path: &[TileCoord]) {
    for pair in path.windows(2) {
        let action = ActionState::from_held([action_toward(pair[0], pair[1])]);
        for _ in 0..16 {
            session.advance(action).expect("session tick succeeds");
            if session.snapshot().player_tile() == Some(pair[1]) {
                break;
            }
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
