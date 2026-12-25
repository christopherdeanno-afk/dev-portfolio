//! Non-authoritative audio-device boundary with null and recording providers.

#[cfg(feature = "sdl3-platform")]
pub mod sdl3;

/// A semantic audio request emitted by a future audio/gameplay adapter.
#[derive(Clone, Debug, Eq, PartialEq)]
pub enum AudioCommand {
    PlayOneShot { cue_id: String, gain_millibels: i16 },
    StopAll,
}

/// Accepts audio requests without exposing device timing to simulation.
pub trait AudioBackend {
    fn submit(&mut self, command: AudioCommand);
}

/// A device-free audio backend for headless execution.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct NullAudio;

impl AudioBackend for NullAudio {
    fn submit(&mut self, _command: AudioCommand) {}
}

/// A deterministic recording backend used by tests and mock hosts.
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct RecordingAudio {
    commands: Vec<AudioCommand>,
}

impl RecordingAudio {
    #[must_use]
    pub const fn new() -> Self {
        Self {
            commands: Vec::new(),
        }
    }

    #[must_use]
    pub fn commands(&self) -> &[AudioCommand] {
        &self.commands
    }
}

impl AudioBackend for RecordingAudio {
    fn submit(&mut self, command: AudioCommand) {
        self.commands.push(command);
    }
}
