//! Contract for the first simple enemy chase AI behavior.

use std::collections::{BTreeSet, VecDeque};

use procedural_snes_plus_game::{
    game::expedition_session::{ExpeditionSessionPhase, GeneratedExpeditionSession},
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

fn generated_world_for_slot(
    content_catalog: &ValdothPass08Catalog,
    encounter_catalog: &ValdothEncounterCatalog,
    seed: MasterSeed,
    dungeon_slot: u8,
) -> procedural_snes_plus_game::world::world_state::GeneratedExpeditionWorld {
    let preview = ValdothExpeditionPreviewGenerator
        .generate(content_catalog, seed, dungeon_slot)
        .expect("preview generates");
    let encounter = ValdothDungeonEncounterPlanGenerator
        .generate(
            encounter_catalog,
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
        .generate(encounter_catalog, seed, &encounter)
        .expect("Floor 1 combat intent generates");
    preview
        .into_runtime_world_with_floor_one_encounter(encounter)
        .expect("matched encounter attaches")
        .with_floor_one_population(population)
        .expect("matched population attaches")
        .with_floor_one_combat_intent(combat_intent)
        .expect("matched combat intent attaches")
}

#[test]
fn generated_floor_one_with_chase_ai_remains_completable_through_combat() {
    // NOTE: Chase AI behavior correctness is verified by unit tests in expedition_session.rs.
    // This integration test focuses on: floors with chase AI remain completable via combat.

    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x29; 32]);
    let dungeon_slot = 1;

    let world = generated_world_for_slot(&content_catalog, &encounter_catalog, seed, dungeon_slot);
    let mut session = GeneratedExpeditionSession::new(world).expect("session starts");

    // Walk to Floor 1
    walk_to_floor_one(&mut session);

    assert_eq!(
        session.snapshot().phase(),
        ExpeditionSessionPhase::ExploringDungeonFloorOne
    );

    let initial_actor_count = session.snapshot().active_floor_actors().len();
    assert!(initial_actor_count > 0, "Floor 1 should have actors");

    // Attempt to reach descent using movement + combat
    // With AI enabled, actors chase the player and can block paths
    // The player must use melee combat to clear blocking enemies
    let descent_reached = try_reach_descent_with_combat(&mut session, 5000);

    assert!(
        descent_reached,
        "Floor 1 with chase AI must remain completable through movement + combat. \
         If this fails, it indicates a real defect in AI/combat/collision behavior \
         that makes progression impossible."
    );
}

fn try_reach_descent_with_combat(
    session: &mut GeneratedExpeditionSession,
    max_ticks: usize,
) -> bool {
    let mut remaining = max_ticks;
    while remaining > 0 {
        let snapshot = session.snapshot();
        match snapshot.phase() {
            ExpeditionSessionPhase::ExploringDungeonFloorTwo
            | ExpeditionSessionPhase::FloorOneComplete => return true,
            ExpeditionSessionPhase::PlayerDefeated => return false,
            ExpeditionSessionPhase::LastStand => {
                // In a last-stand window the player is invulnerable and must
                // kill the tagged attacker before the timer expires. Drop the
                // descent route and focus on the attacker.
                for _ in 0..16 {
                    if remaining == 0 {
                        break;
                    }
                    let step = session.snapshot();
                    let action = if let (Some(player_tile), Some(attacker_id)) =
                        (step.player_tile(), step.last_stand_attacker())
                    {
                        step.active_floor_actors()
                            .iter()
                            .find(|a| a.id() == attacker_id)
                            .map_or(SemanticAction::MoveDown, |actor| {
                                action_toward_dominant(player_tile, actor.tile())
                            })
                    } else {
                        SemanticAction::MoveDown
                    };
                    session
                        .advance(ActionState::from_held_and_pressed(
                            [action],
                            [SemanticAction::Attack],
                        ))
                        .expect("tick");
                    remaining -= 1;
                    if session.snapshot().phase() != ExpeditionSessionPhase::LastStand {
                        break;
                    }
                }
                continue;
            }
            _ => {}
        }
        let player_tile = snapshot.player_tile().expect("player has tile");
        let descent_tile = snapshot.objective();

        // Re-plan a BFS route to the descent each step. Prefer a route around
        // current actor tiles; if chasing actors block every route, plan
        // through them and rely on melee to clear the blocker.
        let blocked_actor_tiles = snapshot
            .active_floor_actors()
            .into_iter()
            .map(|actor| actor.tile())
            .collect::<BTreeSet<_>>();
        let path = walkable_path(
            snapshot.tiles(),
            player_tile,
            descent_tile,
            &blocked_actor_tiles,
        )
        .or_else(|| {
            walkable_path(
                snapshot.tiles(),
                player_tile,
                descent_tile,
                &BTreeSet::new(),
            )
        });
        let Some(path) = path else {
            return false;
        };
        if path.len() < 2 {
            // Standing on the descent tile: one idle tick resolves completion.
            session.advance(ActionState::default()).expect("tick");
            remaining -= 1;
            continue;
        }
        let next_tile = path[1];
        let action = action_toward(player_tile, next_tile);

        // Walk toward the next route tile, swinging melee so any blocking
        // actor in the movement direction is damaged/despawned.
        for _ in 0..16 {
            if remaining == 0 {
                break;
            }
            session
                .advance(ActionState::from_held_and_pressed(
                    [action],
                    [SemanticAction::Attack],
                ))
                .expect("tick");
            remaining -= 1;
            let step_snapshot = session.snapshot();
            if step_snapshot.phase() != ExpeditionSessionPhase::ExploringDungeonFloorOne {
                break;
            }
            if step_snapshot.player_tile() == Some(next_tile) {
                break;
            }
        }
    }
    matches!(
        session.snapshot().phase(),
        ExpeditionSessionPhase::ExploringDungeonFloorTwo | ExpeditionSessionPhase::FloorOneComplete
    )
}

#[test]
fn every_dungeon_slot_floor_one_is_completable_through_combat() {
    // Dynamic traversal contract: every slot's Floor 1 remains completable
    // with AI and combat-intent-derived health enabled. This does not disable
    // AI, delete collision, or bypass combat.

    let content_catalog = ValdothPass08Catalog::load_development().expect("package validates");
    let encounter_catalog = ValdothEncounterCatalog::load_from(content_catalog.package_root())
        .expect("tactical records validate");
    let seed = MasterSeed::from_bytes([0x2A; 32]);

    for dungeon_slot in 1..=25 {
        let world =
            generated_world_for_slot(&content_catalog, &encounter_catalog, seed, dungeon_slot);
        let mut session = GeneratedExpeditionSession::new(world).expect("session starts");

        walk_to_floor_one(&mut session);
        assert_eq!(
            session.snapshot().phase(),
            ExpeditionSessionPhase::ExploringDungeonFloorOne,
            "slot {dungeon_slot} must reach Floor 1"
        );

        let reached = try_reach_descent_with_combat(&mut session, 5000);
        if !reached {
            let snapshot = session.snapshot();
            panic!(
                "slot {dungeon_slot} did not complete: phase {:?}, player_health {}, actors {}",
                snapshot.phase(),
                snapshot.player_health().current(),
                snapshot.active_floor_actors().len()
            );
        }
    }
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

fn action_toward_dominant(from: TileCoord, to: TileCoord) -> SemanticAction {
    let dx = to.x() - from.x();
    let dy = to.y() - from.y();
    if dx == 0 && dy == 0 {
        return SemanticAction::MoveDown;
    }
    if dx.abs() >= dy.abs() {
        if dx > 0 {
            SemanticAction::MoveRight
        } else {
            SemanticAction::MoveLeft
        }
    } else if dy > 0 {
        SemanticAction::MoveDown
    } else {
        SemanticAction::MoveUp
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
