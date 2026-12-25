//! Deterministic host-service composition for tests without OS devices.

use crate::platform::{
    PlatformServices,
    audio_backend::RecordingAudio,
    clock::ManualClock,
    input_backend::{DeviceInputEvent, ScriptedInput},
};

/// A mock platform whose clock, input sequence, and audio log are fully caller-owned.
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct MockPlatform {
    clock: ManualClock,
    input: ScriptedInput,
    audio: RecordingAudio,
}

impl MockPlatform {
    #[must_use]
    pub const fn new() -> Self {
        Self {
            clock: ManualClock::new(),
            input: ScriptedInput::new(),
            audio: RecordingAudio::new(),
        }
    }

    /// Queues a normalized host event in deterministic FIFO order.
    pub fn queue_input(&mut self, event: DeviceInputEvent) {
        self.input.push(event);
    }
}

impl PlatformServices for MockPlatform {
    type Clock = ManualClock;
    type Input = ScriptedInput;
    type Audio = RecordingAudio;

    fn clock(&self) -> &Self::Clock {
        &self.clock
    }

    fn clock_mut(&mut self) -> &mut Self::Clock {
        &mut self.clock
    }

    fn input_mut(&mut self) -> &mut Self::Input {
        &mut self.input
    }

    fn audio_mut(&mut self) -> &mut Self::Audio {
        &mut self.audio
    }
}
