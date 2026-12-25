//! Replaceable, non-authoritative platform services.
//!
//! Platform clocks, devices, graphics, and audio never mutate simulation or
//! persistent state. Headless/mock services remain dependency-free; the optional
//! SDL3 test-room adapter is contained to non-authoritative presentation work.

pub mod audio_backend;
pub mod clock;
pub mod graphics_backend;
pub mod headless;
pub mod input_backend;
pub mod mock;

use crate::platform::{
    audio_backend::AudioBackend, clock::MonotonicClock, input_backend::InputBackend,
};

/// A bundle of replaceable host services that remains outside authoritative state.
pub trait PlatformServices {
    type Clock: MonotonicClock;
    type Input: InputBackend;
    type Audio: AudioBackend;

    fn clock(&self) -> &Self::Clock;
    fn clock_mut(&mut self) -> &mut Self::Clock;
    fn input_mut(&mut self) -> &mut Self::Input;
    fn audio_mut(&mut self) -> &mut Self::Audio;
}
