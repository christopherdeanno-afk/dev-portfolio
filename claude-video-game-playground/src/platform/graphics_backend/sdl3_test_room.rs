//! Narrow SDL3 window, event, 2D-canvas, and generated-tone host adapter.

use std::{collections::BTreeMap, env, fmt, path::PathBuf};

use sdl3::{
    event::{Event, WindowEvent},
    pixels::{Color, FColor},
    rect::Rect,
    render::{FPoint, ScaleMode, Texture, Vertex, WindowCanvas},
    surface::Surface,
};

use crate::{
    platform::{
        audio_backend::{AudioCommand, sdl3::Sdl3TestToneAudio},
        input_backend::{DeviceInputEvent, sdl3::normalize_sdl3_event},
    },
    rendering::{
        DrawCommand, LOCAL_LOOP_CONFIRM_CUE_ID, LogicalRect, PresentationFrame, Rgba,
        RuntimeArtFrame,
    },
};

const WINDOW_SCALE: f32 = 3.0;

#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Sdl3GraphicsHostError {
    operation: &'static str,
    detail: String,
}

impl Sdl3GraphicsHostError {
    fn from_sdl(operation: &'static str, error: sdl3::Error) -> Self {
        Self {
            operation,
            detail: error.to_string(),
        }
    }

    fn from_audio(error: crate::platform::audio_backend::sdl3::Sdl3AudioError) -> Self {
        Self {
            operation: "local-loop test audio",
            detail: error.to_string(),
        }
    }

    fn presentation(operation: &'static str) -> Self {
        Self {
            operation,
            detail: sdl3::get_error().to_string(),
        }
    }

    fn runtime_art(detail: impl Into<String>) -> Self {
        Self {
            operation: "load or present processed runtime art",
            detail: detail.into(),
        }
    }
}

impl fmt::Display for Sdl3GraphicsHostError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(formatter, "{}: {}", self.operation, self.detail)
    }
}

impl std::error::Error for Sdl3GraphicsHostError {}

/// Device events received during a host frame. The platform reports them but
/// does not interpret semantic actions or mutate gameplay state.
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct HostFrameInput {
    close_requested: bool,
    device_events: Vec<DeviceInputEvent>,
}

impl HostFrameInput {
    #[must_use]
    pub const fn close_requested(&self) -> bool {
        self.close_requested
    }

    #[must_use]
    pub fn device_events(&self) -> &[DeviceInputEvent] {
        &self.device_events
    }
}

/// SDL stays below the application composition boundary. It knows only device
/// events, renderer-neutral frames, and the temporary generated confirmation
/// tone; it cannot import or mutate game/world/save state.
pub struct Sdl3GraphicsHost {
    // This must precede `canvas`: with SDL3's explicitly opted-in
    // `unsafe_textures` API, the cache drops before its parent renderer.  The
    // cache is private, created only from this canvas, and never crosses to a
    // different canvas or thread.
    textures: Sdl3TextureCache,
    _sdl: sdl3::Sdl,
    _gamepad: sdl3::GamepadSubsystem,
    canvas: WindowCanvas,
    event_pump: sdl3::EventPump,
    audio: Sdl3TestToneAudio,
}

/// Owns the small verified BMP texture set for one SDL host.  The enum values
/// are stable presentation identities; SDL textures remain adapter-local
/// handles and never enter game/world/save state.
struct Sdl3TextureCache {
    entries: BTreeMap<RuntimeArtFrame, Texture>,
    asset_root: PathBuf,
}

impl Sdl3TextureCache {
    fn load(canvas: &WindowCanvas) -> Result<Self, Sdl3GraphicsHostError> {
        let asset_root = locate_runtime_asset_root()?;
        let texture_creator = canvas.texture_creator();
        let mut entries = BTreeMap::new();
        for frame in RuntimeArtFrame::ALL {
            let path = asset_root.join(frame.bundle_relative_path());
            let surface = Surface::load_bmp(&path).map_err(|error| {
                Sdl3GraphicsHostError::runtime_art(format!(
                    "could not load {} ({error})",
                    path.display()
                ))
            })?;
            let mut texture = texture_creator
                .create_texture_from_surface(&surface)
                .map_err(|error| {
                    Sdl3GraphicsHostError::runtime_art(format!(
                        "could not create a texture for {} ({error})",
                        path.display()
                    ))
                })?;
            texture.set_scale_mode(ScaleMode::Nearest);
            if entries.insert(frame, texture).is_some() {
                return Err(Sdl3GraphicsHostError::runtime_art(format!(
                    "duplicate runtime art identity {}",
                    frame.stable_id()
                )));
            }
        }
        Ok(Self {
            entries,
            asset_root,
        })
    }

    fn copy_to(
        &self,
        canvas: &mut WindowCanvas,
        frame: RuntimeArtFrame,
        destination: LogicalRect,
    ) -> Result<(), Sdl3GraphicsHostError> {
        let texture = self.entries.get(&frame).ok_or_else(|| {
            Sdl3GraphicsHostError::runtime_art(format!(
                "{} was requested but is absent from the host cache rooted at {}",
                frame.stable_id(),
                self.asset_root.display()
            ))
        })?;
        canvas
            .copy(
                texture,
                None,
                Rect::new(
                    destination.x,
                    destination.y,
                    destination.width,
                    destination.height,
                ),
            )
            .map_err(|error| {
                Sdl3GraphicsHostError::runtime_art(format!(
                    "could not draw {} ({error})",
                    frame.stable_id()
                ))
            })
    }
}

/// Finds the root containing the packaged `assets/processed` tree.  Cargo runs
/// resolve from the repository working directory; a player package resolves
/// from the directory beside the executable.  No system asset installation is
/// consulted.
fn locate_runtime_asset_root() -> Result<PathBuf, Sdl3GraphicsHostError> {
    let mut candidates = Vec::new();
    let working_directory = env::current_dir().map_err(|error| {
        Sdl3GraphicsHostError::runtime_art(format!("could not read working directory ({error})"))
    })?;
    candidates.push(working_directory);
    if let Ok(executable) = env::current_exe() {
        if let Some(parent) = executable.parent() {
            candidates.push(parent.to_path_buf());
        }
    }
    candidates.sort();
    candidates.dedup();
    for candidate in candidates {
        if RuntimeArtFrame::ALL
            .iter()
            .all(|frame| candidate.join(frame.bundle_relative_path()).is_file())
        {
            return Ok(candidate);
        }
    }
    Err(Sdl3GraphicsHostError::runtime_art(format!(
        "could not find all {} processed BMP frames from the working directory or executable directory; package assets/processed with the game",
        RuntimeArtFrame::ALL.len()
    )))
}

impl Sdl3GraphicsHost {
    pub fn open() -> Result<Self, Sdl3GraphicsHostError> {
        let sdl = sdl3::init()
            .map_err(|error| Sdl3GraphicsHostError::from_sdl("initialize SDL3", error))?;
        let video = sdl.video().map_err(|error| {
            Sdl3GraphicsHostError::from_sdl("initialize video subsystem", error)
        })?;
        let gamepad = sdl.gamepad().map_err(|error| {
            Sdl3GraphicsHostError::from_sdl("initialize gamepad subsystem", error)
        })?;
        let mut canvas = video
            .window_and_renderer("Procedural SNES+ — Local Loop", 960, 540)
            .map_err(|error| {
                Sdl3GraphicsHostError::from_sdl("create window and 2D renderer", error)
            })?;
        canvas
            .set_scale(WINDOW_SCALE, WINDOW_SCALE)
            .map_err(|error| Sdl3GraphicsHostError::from_sdl("set logical pixel scale", error))?;
        let event_pump = sdl
            .event_pump()
            .map_err(|error| Sdl3GraphicsHostError::from_sdl("create event pump", error))?;
        let audio = Sdl3TestToneAudio::open(&sdl).map_err(Sdl3GraphicsHostError::from_audio)?;
        let textures = Sdl3TextureCache::load(&canvas)?;

        Ok(Self {
            textures,
            _sdl: sdl,
            _gamepad: gamepad,
            canvas,
            event_pump,
            audio,
        })
    }

    /// Polls host events in arrival order. This returns physical controls only;
    /// the app's semantic-input layer owns action mapping and tick consumption.
    pub fn poll_frame_input(&mut self) -> HostFrameInput {
        let mut input = HostFrameInput::default();
        for event in self.event_pump.poll_iter() {
            match event {
                Event::Quit { .. }
                | Event::Window {
                    win_event: WindowEvent::CloseRequested,
                    ..
                } => input.close_requested = true,
                _ => {
                    if let Some(event) = normalize_sdl3_event(&event) {
                        input.device_events.push(event);
                    }
                }
            }
        }
        input
    }

    /// Retains the Pass 8 generated-tone proof without presenting it as final
    /// game audio. The caller decides when a semantic confirmation occurred.
    pub fn play_confirmation_chime(&mut self) -> Result<(), Sdl3GraphicsHostError> {
        self.audio
            .submit_checked(AudioCommand::PlayOneShot {
                cue_id: LOCAL_LOOP_CONFIRM_CUE_ID.to_owned(),
                gain_millibels: 0,
            })
            .map_err(Sdl3GraphicsHostError::from_audio)
    }

    /// Presents a renderer-neutral command frame. It cannot reach gameplay
    /// state, generation, saves, or authoritative input policy.
    pub fn present(&mut self, frame: &PresentationFrame) -> Result<(), Sdl3GraphicsHostError> {
        for command in frame.commands() {
            match command {
                DrawCommand::Clear(color) => {
                    self.canvas.set_draw_color(to_sdl_color(*color));
                    self.canvas.clear();
                }
                DrawCommand::FillRect { rect, color, .. } => {
                    self.canvas.set_draw_color(to_sdl_color(*color));
                    self.canvas
                        .fill_rect(Rect::new(rect.x, rect.y, rect.width, rect.height))
                        .map_err(|error| {
                            Sdl3GraphicsHostError::from_sdl("fill local-loop rectangle", error)
                        })?;
                }
                DrawCommand::Tile {
                    rect, color, art, ..
                }
                | DrawCommand::Sprite {
                    rect, color, art, ..
                } => {
                    if let Some(art) = art {
                        self.textures.copy_to(&mut self.canvas, *art, *rect)?;
                    } else {
                        self.canvas.set_draw_color(to_sdl_color(*color));
                        self.canvas
                            .fill_rect(Rect::new(rect.x, rect.y, rect.width, rect.height))
                            .map_err(|error| {
                                Sdl3GraphicsHostError::from_sdl(
                                    "fill local-loop fallback rectangle",
                                    error,
                                )
                            })?;
                    }
                }
                DrawCommand::Quad {
                    points, color, art, ..
                } => {
                    self.render_quad(*points, *color, *art)?;
                }
            }
        }
        if self.canvas.present() {
            Ok(())
        } else {
            Err(Sdl3GraphicsHostError::presentation(
                "present local-loop frame",
            ))
        }
    }

    fn render_quad(
        &mut self,
        points: [crate::rendering::LogicalPoint; 4],
        color: Rgba,
        art: Option<RuntimeArtFrame>,
    ) -> Result<(), Sdl3GraphicsHostError> {
        let vertex_color = FColor::RGBA(
            f32::from(color.red) / 255.0,
            f32::from(color.green) / 255.0,
            f32::from(color.blue) / 255.0,
            f32::from(color.alpha) / 255.0,
        );
        let vertices = [
            Vertex {
                position: FPoint::new(points[0].x as f32, points[0].y as f32),
                color: vertex_color,
                tex_coord: FPoint::new(0.0, 0.0),
            },
            Vertex {
                position: FPoint::new(points[1].x as f32, points[1].y as f32),
                color: vertex_color,
                tex_coord: FPoint::new(1.0, 0.0),
            },
            Vertex {
                position: FPoint::new(points[2].x as f32, points[2].y as f32),
                color: vertex_color,
                tex_coord: FPoint::new(1.0, 1.0),
            },
            Vertex {
                position: FPoint::new(points[3].x as f32, points[3].y as f32),
                color: vertex_color,
                tex_coord: FPoint::new(0.0, 1.0),
            },
        ];
        let indices = [0_u8, 1, 2, 0, 2, 3];
        let texture = art.and_then(|frame| self.textures.entries.get(&frame));
        self.canvas
            .render_geometry(&vertices, texture, indices.as_slice())
            .map_err(|error| Sdl3GraphicsHostError::from_sdl("draw projected quad", error))
    }
}

fn to_sdl_color(color: Rgba) -> Color {
    Color::RGBA(color.red, color.green, color.blue, color.alpha)
}
