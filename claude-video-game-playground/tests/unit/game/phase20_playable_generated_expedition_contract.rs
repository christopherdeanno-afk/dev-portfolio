//! End-to-end deterministic contract for the first playable generated expedition.

use std::collections::VecDeque;

use procedural_snes_plus_game::{
    game::expedition_session::{ExpeditionSessionPhase, GeneratedExpeditionSession},
    generation::{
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
fn every_valdoth_world_can_be_walked_from_town_through_floor_one_descent() {
    let catalog = ValdothPass08Catalog::load_development().expect("catalog validates");
    let generator = ValdothExpeditionPreviewGenerator::default();
    let seed = MasterSeed::from_bytes([0x20; 32]);

    for slot in 1..=25 {
        let world = generator
            .generate(&catalog, seed, slot)
            .expect("generated preview exists")
            .into_runtime_world();
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");
        let initial = session.snapshot();

        assert_eq!(initial.phase(), ExpeditionSessionPhase::ExploringOverworld);
        assert_eq!(initial.region_slot(), slot);
        assert_eq!(initial.master_seed(), seed);
        assert_eq!(initial.lineage().content_version(), "valdoth.content.0_9_0");
        assert_eq!(
            initial.lineage().world_slice_generator_version(),
            "valdoth-world-slice-v1"
        );
        assert_eq!(
            initial.lineage().expedition_preview_generator_version(),
            "valdoth-expedition-preview-v2"
        );
        assert_eq!(
            initial.lineage().dungeon_preview_generator_version(),
            "valdoth-dungeon-preview-v2"
        );
        assert_eq!(initial.player_tile(), Some(initial.layout().arrival()));

        let entry = walk_to_current_objective(&mut session);
        assert!(entry.transitioned_to_dungeon());
        assert!(!entry.reached_floor_one_descent());
        let dungeon = session.snapshot();
        assert_eq!(
            dungeon.phase(),
            ExpeditionSessionPhase::ExploringDungeonFloorOne
        );
        assert_eq!(dungeon.player_tile(), Some(dungeon.layout().arrival()));

        let descent = walk_to_current_objective(&mut session);
        assert!(!descent.transitioned_to_dungeon());
        assert!(descent.reached_floor_one_descent());
        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::ExploringDungeonFloorTwo
        );

        let final_descent = walk_to_current_objective(&mut session);
        assert!(!final_descent.transitioned_to_dungeon());
        assert!(!final_descent.reached_floor_one_descent());
        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::FloorTwoComplete
        );

        let before = session.snapshot();
        let before_player = before.player();
        let before_tick = before.tick();
        session
            .advance(ActionState::from_held([SemanticAction::MoveRight]))
            .expect("completion tick remains valid");
        let after = session.snapshot();
        assert_eq!(after.player(), before_player);
        assert_eq!(after.tick(), before_tick + 1);
    }
}

fn walk_to_current_objective(
    session: &mut GeneratedExpeditionSession,
) -> procedural_snes_plus_game::game::expedition_session::ExpeditionAdvance {
    let snapshot = session.snapshot();
    let phase = snapshot.phase();
    let start = snapshot
        .player_tile()
        .expect("generated player collision footprint fits a tile coordinate");
    let path = walkable_path(snapshot.tiles(), start, snapshot.objective()).unwrap_or_else(|| {
        panic!(
            "no player-clearance path in {:?} from {:?} to {:?}",
            snapshot.phase(),
            start,
            snapshot.objective(),
        )
    });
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
    let outcome = session
        .advance(ActionState::default())
        .expect("objective-resolution tick succeeds");
    assert_ne!(session.snapshot().phase(), phase, "objective must resolve");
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
