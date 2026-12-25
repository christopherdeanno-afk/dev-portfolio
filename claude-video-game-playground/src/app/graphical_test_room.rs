//! Player-entry composition for the first graphical local gameplay loop.
//!
//! The application owns semantic input, deterministic local-game ticks, and
//! read-only snapshot presentation. SDL remains a host below this composition.

use std::{fmt, path::PathBuf, thread, time::Duration};

use crate::{
    app::{
        generated_expedition_presentation::{
            frame_from_generated_expedition, frame_from_generated_expedition_session,
            frame_from_generated_expedition_session_isometric,
        },
        local_game_presentation::frame_from_local_game,
        save_menu::SaveMenu,
    },
    game::{
        LocalGameError, LocalGameState,
        expedition_session::{
            ExpeditionSessionError, ExpeditionSessionPhase, GeneratedExpeditionSession,
        },
        expedition_session_save::{
            ExpeditionSessionSave, ExpeditionSessionSaveError, load_from_repository,
        },
    },
    generation::{
        dungeons::{
            encounter_population::{ValdothFloorPopulationError, ValdothFloorPopulationGenerator},
            encounters::{
                ValdothDungeonEncounterPlanGenerator, ValdothEncounterCatalog,
                ValdothEncounterError, combat_intent::ValdothDungeonCombatIntentGenerator,
            },
        },
        master_seed::MasterSeed,
        overworld::{
            ExpeditionPreviewError, ValdothContentError, ValdothExpeditionPreviewGenerator,
            ValdothPass08Catalog,
        },
    },
    input::{ActionEdge, SemanticAction, SemanticInput, test_room_bindings},
    platform::graphics_backend::{Sdl3GraphicsHost, Sdl3GraphicsHostError},
    save::atomic_write::{SaveRepository, SaveSlot, SaveStorageError},
    world::world_state::GeneratedWorldError,
};

const PRESENTATION_FRAME_DELAY: Duration = Duration::from_millis(16);

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
struct LocalLoopOptions {
    scene: GraphicalScene,
    max_frames: Option<u64>,
    presentation_style: PresentationStyle,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum PresentationStyle {
    TopDown,
    Isometric,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum GraphicalScene {
    LocalLoop,
    GeneratedExpeditionPreview {
        master_seed: MasterSeed,
        region_slot: u8,
    },
    GeneratedExpedition {
        master_seed: MasterSeed,
        region_slot: u8,
    },
    CombatSlice {
        master_seed: MasterSeed,
        region_slot: u8,
    },
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum GraphicalSceneRequest {
    LocalLoop,
    GeneratedExpeditionPreview,
    GeneratedExpedition,
    CombatSlice,
}

impl LocalLoopOptions {
    fn parse<I, S>(arguments: I) -> Result<Self, LocalLoopError>
    where
        I: IntoIterator<Item = S>,
        S: AsRef<str>,
    {
        let mut max_frames = None;
        let mut presentation_style = PresentationStyle::TopDown;
        let mut requested_scene = GraphicalSceneRequest::LocalLoop;
        let mut preview_seed = MasterSeed::from_bytes([0x19; 32]);
        let mut preview_region_slot = 1_u8;
        let mut arguments = arguments.into_iter();
        while let Some(argument) = arguments.next() {
            match argument.as_ref() {
                "--local-loop" | "--test-room" => {
                    requested_scene = GraphicalSceneRequest::LocalLoop
                }
                "--generated-preview" => {
                    requested_scene = GraphicalSceneRequest::GeneratedExpeditionPreview
                }
                "--generated-expedition" => {
                    requested_scene = GraphicalSceneRequest::GeneratedExpedition
                }
                "--combat-slice" => requested_scene = GraphicalSceneRequest::CombatSlice,
                "--isometric" | "--iso" => presentation_style = PresentationStyle::Isometric,
                "--local-loop-frames"
                | "--test-room-frames"
                | "--generated-preview-frames"
                | "--generated-expedition-frames"
                | "--combat-slice-frames" => {
                    let value = arguments.next().ok_or(LocalLoopError::MissingFrameCount)?;
                    let parsed = value.as_ref().parse().map_err(|_| {
                        LocalLoopError::InvalidFrameCount(value.as_ref().to_owned())
                    })?;
                    max_frames = Some(parsed);
                }
                "--generated-preview-seed"
                | "--generated-expedition-seed"
                | "--combat-slice-seed" => {
                    let value = arguments.next().ok_or(LocalLoopError::MissingPreviewSeed)?;
                    preview_seed = MasterSeed::from_hex(value.as_ref()).map_err(|_| {
                        LocalLoopError::InvalidPreviewSeed(value.as_ref().to_owned())
                    })?;
                }
                "--generated-preview-region"
                | "--generated-expedition-region"
                | "--combat-slice-region" => {
                    let value = arguments
                        .next()
                        .ok_or(LocalLoopError::MissingPreviewRegion)?;
                    preview_region_slot = value.as_ref().parse().map_err(|_| {
                        LocalLoopError::InvalidPreviewRegion(value.as_ref().to_owned())
                    })?;
                    if !(1..=25).contains(&preview_region_slot) {
                        return Err(LocalLoopError::InvalidPreviewRegion(
                            value.as_ref().to_owned(),
                        ));
                    }
                }
                "--help" | "-h" => return Err(LocalLoopError::HelpRequested),
                value => return Err(LocalLoopError::UnknownArgument(value.to_owned())),
            }
        }
        let scene = match requested_scene {
            GraphicalSceneRequest::LocalLoop => GraphicalScene::LocalLoop,
            GraphicalSceneRequest::GeneratedExpeditionPreview => {
                GraphicalScene::GeneratedExpeditionPreview {
                    master_seed: preview_seed,
                    region_slot: preview_region_slot,
                }
            }
            GraphicalSceneRequest::GeneratedExpedition => GraphicalScene::GeneratedExpedition {
                master_seed: preview_seed,
                region_slot: preview_region_slot,
            },
            GraphicalSceneRequest::CombatSlice => GraphicalScene::CombatSlice {
                master_seed: preview_seed,
                region_slot: preview_region_slot,
            },
        };
        Ok(Self {
            scene,
            max_frames,
            presentation_style,
        })
    }
}

#[derive(Debug)]
pub enum LocalLoopError {
    MissingFrameCount,
    InvalidFrameCount(String),
    MissingPreviewSeed,
    InvalidPreviewSeed(String),
    MissingPreviewRegion,
    InvalidPreviewRegion(String),
    UnknownArgument(String),
    HelpRequested,
    Platform(Sdl3GraphicsHostError),
    Simulation(LocalGameError),
    ExpeditionSession(ExpeditionSessionError),
    Content(ValdothContentError),
    Encounter(ValdothEncounterError),
    Population(ValdothFloorPopulationError),
    Generation(ExpeditionPreviewError),
    World(GeneratedWorldError),
    Save(ExpeditionSessionSaveError),
    SaveStorage(SaveStorageError),
}

impl LocalLoopError {
    pub fn exit_code(&self) -> u8 {
        match self {
            Self::MissingFrameCount
            | Self::InvalidFrameCount(_)
            | Self::MissingPreviewSeed
            | Self::InvalidPreviewSeed(_)
            | Self::MissingPreviewRegion
            | Self::InvalidPreviewRegion(_)
            | Self::UnknownArgument(_)
            | Self::HelpRequested => 2,
            Self::Platform(_)
            | Self::Simulation(_)
            | Self::ExpeditionSession(_)
            | Self::Content(_)
            | Self::Encounter(_)
            | Self::Population(_)
            | Self::Generation(_) => 70,
            Self::World(_) => 70,
            Self::Save(_) | Self::SaveStorage(_) => 70,
        }
    }
}

impl fmt::Display for LocalLoopError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::MissingFrameCount => {
                write!(
                    formatter,
                    "--local-loop-frames requires an unsigned integer"
                )
            }
            Self::InvalidFrameCount(value) => {
                write!(formatter, "invalid local-loop frame count: {value}")
            }
            Self::MissingPreviewSeed => {
                write!(
                    formatter,
                    "--generated-preview-seed requires a 64-digit hexadecimal seed"
                )
            }
            Self::InvalidPreviewSeed(value) => {
                write!(formatter, "invalid generated-preview seed: {value}")
            }
            Self::MissingPreviewRegion => {
                write!(
                    formatter,
                    "--generated-preview-region requires an integer in 1..=25"
                )
            }
            Self::InvalidPreviewRegion(value) => {
                write!(formatter, "invalid generated-preview region slot: {value}")
            }
            Self::UnknownArgument(value) => {
                write!(formatter, "unknown graphical local-loop argument: {value}")
            }
            Self::HelpRequested => write!(
                formatter,
                "usage: procedural-snes-plus-game [--local-loop] [--local-loop-frames <count>] [--generated-preview --generated-preview-region <1..=25> --generated-preview-seed <64-hex> --generated-preview-frames <count>] [--generated-expedition --generated-expedition-region <1..=25> --generated-expedition-seed <64-hex> --generated-expedition-frames <count>] [--combat-slice --combat-slice-region <1..=25> --combat-slice-seed <64-hex> --combat-slice-frames <count>] [--isometric]"
            ),
            Self::Platform(error) => {
                write!(formatter, "platform setup or presentation failed: {error}")
            }
            Self::Simulation(error) => write!(formatter, "local simulation failed: {error}"),
            Self::ExpeditionSession(error) => {
                write!(formatter, "generated expedition session failed: {error}")
            }
            Self::Content(error) => write!(formatter, "Valdoth content failed validation: {error}"),
            Self::Encounter(error) => {
                write!(
                    formatter,
                    "Valdoth authored encounter planning failed: {error}"
                )
            }
            Self::Population(error) => {
                write!(
                    formatter,
                    "Valdoth Floor 1 population planning failed: {error}"
                )
            }
            Self::Generation(error) => {
                write!(formatter, "generated expedition preview failed: {error}")
            }
            Self::World(error) => write!(
                formatter,
                "generated expedition world handoff failed: {error}"
            ),
            Self::Save(error) => write!(formatter, "save/load failed: {error}"),
            Self::SaveStorage(error) => write!(formatter, "save storage failed: {error}"),
        }
    }
}

impl std::error::Error for LocalLoopError {}

impl From<Sdl3GraphicsHostError> for LocalLoopError {
    fn from(error: Sdl3GraphicsHostError) -> Self {
        Self::Platform(error)
    }
}

impl From<LocalGameError> for LocalLoopError {
    fn from(error: LocalGameError) -> Self {
        Self::Simulation(error)
    }
}

impl From<ExpeditionSessionError> for LocalLoopError {
    fn from(error: ExpeditionSessionError) -> Self {
        Self::ExpeditionSession(error)
    }
}

impl From<ValdothContentError> for LocalLoopError {
    fn from(error: ValdothContentError) -> Self {
        Self::Content(error)
    }
}

impl From<ExpeditionPreviewError> for LocalLoopError {
    fn from(error: ExpeditionPreviewError) -> Self {
        Self::Generation(error)
    }
}

impl From<ValdothEncounterError> for LocalLoopError {
    fn from(error: ValdothEncounterError) -> Self {
        Self::Encounter(error)
    }
}

impl From<ValdothFloorPopulationError> for LocalLoopError {
    fn from(error: ValdothFloorPopulationError) -> Self {
        Self::Population(error)
    }
}

impl From<GeneratedWorldError> for LocalLoopError {
    fn from(error: GeneratedWorldError) -> Self {
        Self::World(error)
    }
}

impl From<ExpeditionSessionSaveError> for LocalLoopError {
    fn from(error: ExpeditionSessionSaveError) -> Self {
        Self::Save(error)
    }
}

impl From<SaveStorageError> for LocalLoopError {
    fn from(error: SaveStorageError) -> Self {
        Self::SaveStorage(error)
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum GraphicalRunMode {
    LocalLoop,
    GeneratedExpeditionPreview,
    GeneratedExpedition,
    CombatSlice,
}

impl GraphicalRunMode {
    #[must_use]
    pub const fn label(self) -> &'static str {
        match self {
            Self::LocalLoop => "player-graphical-local-loop",
            Self::GeneratedExpeditionPreview => "player-graphical-generated-expedition-preview",
            Self::GeneratedExpedition => "player-graphical-generated-expedition",
            Self::CombatSlice => "player-graphical-combat-slice",
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct LocalLoopRunReport {
    pub mode: GraphicalRunMode,
    pub frames_presented: u64,
    pub ticks_executed: u64,
    pub closed_by_user: bool,
}

pub fn run_from_process<I, S>(arguments: I) -> Result<LocalLoopRunReport, LocalLoopError>
where
    I: IntoIterator<Item = S>,
    S: AsRef<str>,
{
    let options = LocalLoopOptions::parse(arguments)?;
    let mut host = Sdl3GraphicsHost::open()?;
    let presentation_style = options.presentation_style;
    match options.scene {
        GraphicalScene::LocalLoop => run_local_loop(&mut host, options.max_frames),
        GraphicalScene::GeneratedExpeditionPreview {
            master_seed,
            region_slot,
        } => {
            let catalog = ValdothPass08Catalog::load_development()?;
            let preview = ValdothExpeditionPreviewGenerator::default().generate(
                &catalog,
                master_seed,
                region_slot,
            )?;
            run_static_preview(&mut host, options.max_frames, &preview)
        }
        GraphicalScene::GeneratedExpedition {
            master_seed,
            region_slot,
        } => {
            let catalog = ValdothPass08Catalog::load_development()?;
            let encounter_catalog = ValdothEncounterCatalog::load_from(catalog.package_root())?;
            let preview = ValdothExpeditionPreviewGenerator::default().generate(
                &catalog,
                master_seed,
                region_slot,
            )?;
            let encounter = ValdothDungeonEncounterPlanGenerator::default().generate(
                &encounter_catalog,
                master_seed,
                region_slot,
                preview.dungeon().floor_number(),
            )?;
            let population = ValdothFloorPopulationGenerator::default().generate(
                master_seed,
                preview.dungeon().tiles(),
                preview.dungeon().entrance(),
                preview.dungeon().descent(),
                &encounter,
            )?;
            let combat_intent = ValdothDungeonCombatIntentGenerator::default().generate(
                &encounter_catalog,
                master_seed,
                &encounter,
            )?;
            let world = preview
                .into_runtime_world_with_floor_one_encounter(encounter)?
                .with_floor_one_population(population)?
                .with_floor_one_combat_intent(combat_intent)?;
            let mut session = GeneratedExpeditionSession::new(world)?;
            run_generated_expedition_loop(
                &mut host,
                GraphicalRunMode::GeneratedExpedition,
                options.max_frames,
                presentation_style,
                &mut session,
                &catalog,
                &encounter_catalog,
            )
        }
        GraphicalScene::CombatSlice {
            master_seed,
            region_slot,
        } => {
            let catalog = ValdothPass08Catalog::load_development()?;
            let encounter_catalog = ValdothEncounterCatalog::load_from(catalog.package_root())?;
            let preview = ValdothExpeditionPreviewGenerator::default().generate(
                &catalog,
                master_seed,
                region_slot,
            )?;
            let encounter = ValdothDungeonEncounterPlanGenerator::default().generate(
                &encounter_catalog,
                master_seed,
                region_slot,
                preview.dungeon().floor_number(),
            )?;
            let population = ValdothFloorPopulationGenerator::default().generate(
                master_seed,
                preview.dungeon().tiles(),
                preview.dungeon().entrance(),
                preview.dungeon().descent(),
                &encounter,
            )?;
            let combat_intent = ValdothDungeonCombatIntentGenerator::default().generate(
                &encounter_catalog,
                master_seed,
                &encounter,
            )?;
            let world = preview
                .into_runtime_world_with_floor_one_encounter(encounter)?
                .with_floor_one_population(population)?
                .with_floor_one_combat_intent(combat_intent)?;
            let mut session = GeneratedExpeditionSession::new(world)?;
            session.start_combat_slice()?;
            run_generated_expedition_loop(
                &mut host,
                GraphicalRunMode::CombatSlice,
                options.max_frames,
                presentation_style,
                &mut session,
                &catalog,
                &encounter_catalog,
            )
        }
    }
}

fn run_local_loop(
    host: &mut Sdl3GraphicsHost,
    max_frames: Option<u64>,
) -> Result<LocalLoopRunReport, LocalLoopError> {
    let mut input = SemanticInput::new(test_room_bindings());
    let mut game = LocalGameState::new();
    let mut frames_presented = 0_u64;
    let mut closed_by_user = false;

    loop {
        let host_input = host.poll_frame_input();
        if host_input.close_requested() {
            closed_by_user = true;
            break;
        }
        let action_edges = input.process_device_events(host_input.device_events().iter().copied());
        if action_edges
            .iter()
            .any(|edge| *edge == ActionEdge::Pressed(SemanticAction::Confirm))
        {
            host.play_confirmation_chime()?;
        }
        game.advance(input.take_action_state())?;
        host.present(&frame_from_local_game(&game.snapshot()))?;
        frames_presented = frames_presented.saturating_add(1);

        if max_frames.is_some_and(|limit| frames_presented >= limit) {
            break;
        }
        if max_frames.is_none() {
            thread::sleep(PRESENTATION_FRAME_DELAY);
        }
    }

    Ok(LocalLoopRunReport {
        mode: GraphicalRunMode::LocalLoop,
        frames_presented,
        ticks_executed: game.tick(),
        closed_by_user,
    })
}

fn run_static_preview(
    host: &mut Sdl3GraphicsHost,
    max_frames: Option<u64>,
    preview: &crate::generation::overworld::GeneratedExpeditionPreview,
) -> Result<LocalLoopRunReport, LocalLoopError> {
    let frame = frame_from_generated_expedition(preview);
    let mut frames_presented = 0_u64;
    let mut closed_by_user = false;

    loop {
        if host.poll_frame_input().close_requested() {
            closed_by_user = true;
            break;
        }
        host.present(&frame)?;
        frames_presented = frames_presented.saturating_add(1);
        if max_frames.is_some_and(|limit| frames_presented >= limit) {
            break;
        }
        if max_frames.is_none() {
            thread::sleep(PRESENTATION_FRAME_DELAY);
        }
    }

    Ok(LocalLoopRunReport {
        mode: GraphicalRunMode::GeneratedExpeditionPreview,
        frames_presented,
        ticks_executed: 0,
        closed_by_user,
    })
}

fn run_generated_expedition_loop(
    host: &mut Sdl3GraphicsHost,
    mode: GraphicalRunMode,
    max_frames: Option<u64>,
    presentation_style: PresentationStyle,
    session: &mut GeneratedExpeditionSession,
    content_catalog: &ValdothPass08Catalog,
    encounter_catalog: &ValdothEncounterCatalog,
) -> Result<LocalLoopRunReport, LocalLoopError> {
    let mut input = SemanticInput::new(test_room_bindings());
    let mut frames_presented = 0_u64;
    let mut closed_by_user = false;
    let mut save_menu = SaveMenu::new();
    let save_dir = PathBuf::from("runtime_data/saves");
    std::fs::create_dir_all(&save_dir).map_err(|error| {
        LocalLoopError::Save(ExpeditionSessionSaveError::SaveStorage(error.to_string()))
    })?;

    loop {
        let host_input = host.poll_frame_input();
        if host_input.close_requested() {
            closed_by_user = true;
            break;
        }

        let action_edges = input.process_device_events(host_input.device_events().iter().copied());
        let menu_was_open = save_menu.is_open();

        for edge in &action_edges {
            if let ActionEdge::Pressed(action) = *edge {
                save_menu.handle_action_edge(action);
            }
        }

        if !menu_was_open && save_menu.is_open() {
            update_slot_occupancy(&mut save_menu, &save_dir)?;
        }

        if save_menu.is_open() {
            // Discard the action state so it does not leak into gameplay while
            // the menu is open.
            let _ = input.take_action_state();

            if let Some(slot) = save_menu.take_save_request() {
                save_to_slot(session, &save_dir, slot)?;
                save_menu.set_slot_occupied(slot, true);
                host.play_confirmation_chime()?;
            }

            if let Some(slot) = save_menu.take_load_request() {
                match load_from_slot(&save_dir, slot, content_catalog, encounter_catalog) {
                    Ok(loaded) => {
                        *session = loaded;
                        save_menu.close();
                        host.play_confirmation_chime()?;
                    }
                    Err(ExpeditionSessionSaveError::NoSave) => {}
                    Err(error) => return Err(error.into()),
                }
            }

            let frame = match presentation_style {
                PresentationStyle::TopDown => {
                    frame_from_generated_expedition_session(session.snapshot(), Some(&save_menu))
                }
                PresentationStyle::Isometric => frame_from_generated_expedition_session_isometric(
                    session.snapshot(),
                    Some(&save_menu),
                ),
            };
            host.present(&frame)?;
        } else {
            let outcome = session.advance(input.take_action_state())?;
            if outcome.transitioned_to_dungeon() || outcome.reached_floor_one_descent() {
                host.play_confirmation_chime()?;
            }

            // Retry the combat slice on Confirm when the player is defeated.
            if session.snapshot().phase() == ExpeditionSessionPhase::PlayerDefeated
                && action_edges
                    .iter()
                    .any(|edge| *edge == ActionEdge::Pressed(SemanticAction::Confirm))
            {
                session.restart_combat_slice()?;
                host.play_confirmation_chime()?;
            } else if matches!(
                session.snapshot().phase(),
                ExpeditionSessionPhase::FloorOneComplete | ExpeditionSessionPhase::FloorTwoComplete
            ) && action_edges
                .iter()
                .any(|edge| *edge == ActionEdge::Pressed(SemanticAction::Confirm))
            {
                session.restart_expedition()?;
                host.play_confirmation_chime()?;
            }

            let frame = match presentation_style {
                PresentationStyle::TopDown => {
                    frame_from_generated_expedition_session(session.snapshot(), None)
                }
                PresentationStyle::Isometric => {
                    frame_from_generated_expedition_session_isometric(session.snapshot(), None)
                }
            };
            host.present(&frame)?;
        }

        frames_presented = frames_presented.saturating_add(1);
        if max_frames.is_some_and(|limit| frames_presented >= limit) {
            break;
        }
        if max_frames.is_none() {
            thread::sleep(PRESENTATION_FRAME_DELAY);
        }
    }

    Ok(LocalLoopRunReport {
        mode,
        frames_presented,
        ticks_executed: session.tick(),
        closed_by_user,
    })
}

fn repository_for_slot(
    save_dir: &PathBuf,
    slot_index: usize,
) -> Result<SaveRepository, SaveStorageError> {
    let name = format!("slot-{}", slot_index + 1);
    let slot = SaveSlot::new(name)?;
    Ok(SaveRepository::new(save_dir, slot))
}

fn save_to_slot(
    session: &GeneratedExpeditionSession,
    save_dir: &PathBuf,
    slot: usize,
) -> Result<(), LocalLoopError> {
    let repository = repository_for_slot(save_dir, slot)?;
    ExpeditionSessionSave::from_session(session)
        .save_to_repository(&repository, env!("CARGO_PKG_VERSION"))?;
    Ok(())
}

fn load_from_slot(
    save_dir: &PathBuf,
    slot: usize,
    content_catalog: &ValdothPass08Catalog,
    encounter_catalog: &ValdothEncounterCatalog,
) -> Result<GeneratedExpeditionSession, ExpeditionSessionSaveError> {
    let repository = repository_for_slot(save_dir, slot)?;
    let (_world, session) = load_from_repository(
        &repository,
        env!("CARGO_PKG_VERSION"),
        content_catalog,
        encounter_catalog,
    )?;
    Ok(session)
}

fn update_slot_occupancy(menu: &mut SaveMenu, save_dir: &PathBuf) -> Result<(), LocalLoopError> {
    use crate::save::recovery::RecoveryOutcome;
    for slot_index in 0..menu.slot_count() {
        let repository = repository_for_slot(save_dir, slot_index)?;
        let occupied = !matches!(repository.recover()?, RecoveryOutcome::NoSave);
        menu.set_slot_occupied(slot_index, occupied);
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_bounded_local_loop_frames_without_constructing_sdl() {
        assert_eq!(
            LocalLoopOptions::parse(["--local-loop", "--local-loop-frames", "3"])
                .expect("valid local-loop options parse"),
            LocalLoopOptions {
                scene: GraphicalScene::LocalLoop,
                max_frames: Some(3),
                presentation_style: PresentationStyle::TopDown,
            }
        );
    }

    #[test]
    fn legacy_test_room_switches_remain_a_cli_alias() {
        assert_eq!(
            LocalLoopOptions::parse(["--test-room", "--test-room-frames", "3"])
                .expect("legacy options parse"),
            LocalLoopOptions {
                scene: GraphicalScene::LocalLoop,
                max_frames: Some(3),
                presentation_style: PresentationStyle::TopDown,
            }
        );
    }

    #[test]
    fn parses_a_bounded_generated_preview_without_constructing_sdl() {
        assert_eq!(
            LocalLoopOptions::parse([
                "--generated-preview",
                "--generated-preview-region",
                "25",
                "--generated-preview-seed",
                "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f",
                "--generated-preview-frames",
                "3",
            ])
            .expect("valid generated-preview options parse"),
            LocalLoopOptions {
                scene: GraphicalScene::GeneratedExpeditionPreview {
                    master_seed: MasterSeed::from_bytes(core::array::from_fn(|index| index as u8)),
                    region_slot: 25,
                },
                max_frames: Some(3),
                presentation_style: PresentationStyle::TopDown,
            }
        );
    }

    #[test]
    fn parses_a_playable_generated_expedition_without_constructing_sdl() {
        assert_eq!(
            LocalLoopOptions::parse([
                "--generated-expedition",
                "--generated-expedition-region",
                "2",
                "--generated-expedition-frames",
                "3",
            ])
            .expect("valid generated-expedition options parse"),
            LocalLoopOptions {
                scene: GraphicalScene::GeneratedExpedition {
                    master_seed: MasterSeed::from_bytes([0x19; 32]),
                    region_slot: 2,
                },
                max_frames: Some(3),
                presentation_style: PresentationStyle::TopDown,
            }
        );
    }

    #[test]
    fn parses_a_direct_to_dungeon_combat_slice_without_constructing_sdl() {
        assert_eq!(
            LocalLoopOptions::parse([
                "--combat-slice",
                "--combat-slice-region",
                "7",
                "--combat-slice-frames",
                "5",
            ])
            .expect("valid combat-slice options parse"),
            LocalLoopOptions {
                scene: GraphicalScene::CombatSlice {
                    master_seed: MasterSeed::from_bytes([0x19; 32]),
                    region_slot: 7,
                },
                max_frames: Some(5),
                presentation_style: PresentationStyle::TopDown,
            }
        );
    }
}
