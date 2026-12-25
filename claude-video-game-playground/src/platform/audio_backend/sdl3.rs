//! A deliberately tiny SDL3 test-tone adapter, not the future game mixer.

use std::fmt;

use sdl3::audio::{AudioFormat, AudioSpec, AudioStreamOwner};

use super::{AudioBackend, AudioCommand};

const SAMPLE_RATE: usize = 48_000;
const TONE_SAMPLES: usize = SAMPLE_RATE / 9;
const HALF_PERIOD_SAMPLES: usize = SAMPLE_RATE / (2 * 660);

#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Sdl3AudioError {
    operation: &'static str,
    detail: String,
}

impl Sdl3AudioError {
    fn from_sdl(operation: &'static str, error: sdl3::Error) -> Self {
        Self {
            operation,
            detail: error.to_string(),
        }
    }
}

impl fmt::Display for Sdl3AudioError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(formatter, "{}: {}", self.operation, self.detail)
    }
}

impl std::error::Error for Sdl3AudioError {}

/// One generated confirmation tone proves the device path without shipping or
/// pretending to own final game audio assets/mixing policy.
pub struct Sdl3TestToneAudio {
    stream: AudioStreamOwner,
}

impl Sdl3TestToneAudio {
    pub fn open(sdl: &sdl3::Sdl) -> Result<Self, Sdl3AudioError> {
        let audio = sdl
            .audio()
            .map_err(|error| Sdl3AudioError::from_sdl("initialize audio subsystem", error))?;
        let spec = AudioSpec {
            freq: Some(SAMPLE_RATE as i32),
            channels: Some(1),
            format: Some(AudioFormat::s16_sys()),
        };
        let device = audio
            .open_playback_device(&spec)
            .map_err(|error| Sdl3AudioError::from_sdl("open default playback device", error))?;
        let stream = device
            .open_device_stream(Some(&spec))
            .map_err(|error| Sdl3AudioError::from_sdl("open playback stream", error))?;
        stream
            .resume()
            .map_err(|error| Sdl3AudioError::from_sdl("start playback stream", error))?;
        Ok(Self { stream })
    }

    pub fn submit_checked(&mut self, command: AudioCommand) -> Result<(), Sdl3AudioError> {
        match command {
            AudioCommand::PlayOneShot { cue_id, .. }
                if cue_id == crate::rendering::LOCAL_LOOP_CONFIRM_CUE_ID =>
            {
                self.stream
                    .put_data_i16(&confirmation_chime_samples())
                    .map_err(|error| Sdl3AudioError::from_sdl("queue confirmation tone", error))
            }
            AudioCommand::StopAll => self
                .stream
                .clear()
                .map_err(|error| Sdl3AudioError::from_sdl("clear playback stream", error)),
            AudioCommand::PlayOneShot { .. } => Ok(()),
        }
    }
}

impl AudioBackend for Sdl3TestToneAudio {
    fn submit(&mut self, command: AudioCommand) {
        // The existing trait intentionally cannot report device failure. The
        // graphical test room uses `submit_checked`; this compatibility method
        // keeps the provider usable by future non-fallible dispatch sites.
        let _ = self.submit_checked(command);
    }
}

fn confirmation_chime_samples() -> Vec<i16> {
    (0..TONE_SAMPLES)
        .map(|index| {
            let remaining = TONE_SAMPLES.saturating_sub(index + 1);
            let envelope = remaining.min(SAMPLE_RATE / 100) as i32;
            let amplitude = (envelope * 2_400 / (SAMPLE_RATE as i32 / 100)) as i16;
            if (index / HALF_PERIOD_SAMPLES) % 2 == 0 {
                amplitude
            } else {
                -amplitude
            }
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn confirmation_tone_has_a_bounded_fade_and_bipolar_waveform() {
        let samples = confirmation_chime_samples();

        assert_eq!(samples.len(), TONE_SAMPLES);
        assert!(samples.iter().any(|sample| *sample > 0));
        assert!(samples.iter().any(|sample| *sample < 0));
        assert_eq!(samples.last(), Some(&0));
    }
}
