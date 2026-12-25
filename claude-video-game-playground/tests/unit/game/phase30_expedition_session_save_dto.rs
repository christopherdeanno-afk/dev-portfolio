//! Contract for the versioned generated expedition session save DTO.
//!
//! This pass proves a real generated session can be encoded to canonical v1
//! bytes, decoded, and reconstituted on top of the same generated world, and
//! that the resumed session stays deterministic from the same action stream.

use std::collections::{BTreeSet, VecDeque};

use procedural_snes_plus_game::{
    game::expedition_session::{ExpeditionSessionPhase, GeneratedExpeditionSession},
    game::expedition_session_save::ExpeditionSessionSave,
    generation::{
        dungeons::{
            encounter_population::ValdothFloorPopulationGenerator,
            encounters::{
                ValdothDungeonEncounterPlanGenerator, ValdothEncounterCatalog,
                combat_intent::ValdothDungeonCombatIntentGenerator,
            },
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
fn generated_session_save_roundtrips_and_stays_deterministic() {
    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x30; 32]);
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
    let combat_intent = ValdothDungeonCombatIntentGenerator
        .generate(&encounter_catalog, seed, &encounter)
        .expect("Floor 1 combat intent generates");
    let world = preview
        .into_runtime_world_with_floor_one_encounter(encounter)
        .expect("matched encounter attaches")
        .with_floor_one_population(population)
        .expect("matched population attaches")
        .with_floor_one_combat_intent(combat_intent)
        .expect("matched combat intent attaches");

    let mut session = GeneratedExpeditionSession::new(world.clone()).expect("session starts");

    // Walk to Floor 1.
    let _outcome = walk_to_overworld_objective(&mut session);
    assert_eq!(
        session.snapshot().phase(),
        ExpeditionSessionPhase::ExploringDungeonFloorOne
    );

    // Run a few Floor 1 ticks to exercise AI and actor state.
    for _ in 0..30 {
        session
            .advance(ActionState::from_held([SemanticAction::MoveRight]))
            .expect("tick advances");
    }

    // Combat intent must be attached for the session world to match the
    // generated world used by the load path.
    assert!(session.snapshot().floor_one_combat_intent().is_some());

    // Save, encode, decode, and load.
    let save = ExpeditionSessionSave::from_session(&session);
    let encoded = save.encode().expect("encode succeeds");
    let decoded = ExpeditionSessionSave::decode(&encoded).expect("decode succeeds");
    let mut loaded = decoded.to_session(world).expect("session reconstitutes");

    assert!(loaded.snapshot().floor_one_combat_intent().is_some());
    assert_eq!(loaded, session);

    // Continue both sessions with the same action stream.
    for _ in 0..60 {
        let action = ActionState::from_held([SemanticAction::MoveDown]);
        session.advance(action).expect("original tick");
        loaded.advance(action).expect("loaded tick");
    }

    assert_eq!(loaded, session);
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

    let snapshot = session.snapshot();
    let start = snapshot.player_tile().expect("player has tile");
    let path = walkable_path(
        snapshot.tiles(),
        start,
        snapshot.objective(),
        &BTreeSet::new(),
    )
    .unwrap_or_else(|| panic!("no path from {:?} to {:?}", start, snapshot.objective()));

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

    session
        .advance(ActionState::default())
        .expect("objective resolution")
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
