//! Presentation-free platform services used by the deterministic headless runner.

use crate::platform::{
    PlatformServices,
    audio_backend::{AudioBackend, NullAudio},
    clock::{ManualClock, MonotonicClock},
    input_backend::{InputBackend, NullInput},
};

/// Device-free host services. Its manual clock never advances unless a caller does.
#[derive(Clone, Debug, Default, Eq, PartialEq)]
pub struct HeadlessPlatform {
    clock: ManualClock,
    input: NullInput,
    audio: NullAudio,
}

impl HeadlessPlatform {
    #[must_use]
    pub fn new() -> Self {
        Self::default()
    }

    /// Advances presentation scheduling time only; it does not tick simulation.
    pub fn advance_presentation_micros(&mut self, elapsed_micros: u64) {
        self.clock.advance_micros(elapsed_micros);
    }
}

impl PlatformServices for HeadlessPlatform {
    type Clock = ManualClock;
    type Input = NullInput;
    type Audio = NullAudio;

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

#[allow(dead_code)]
fn _assert_headless_traits(platform: &mut HeadlessPlatform) {
    let _ = platform.clock().elapsed_micros();
    let _ = platform.input_mut().drain_events();
    platform
        .audio_mut()
        .submit(crate::platform::audio_backend::AudioCommand::StopAll);
}
