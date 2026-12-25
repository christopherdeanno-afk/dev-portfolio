# Audio Architecture

Project-owned lightweight 2D audio abstraction/mixer rather than a general engine graph.

Responsibilities: device acquisition/recovery, music/ambience/SFX/UI buses, volume/mute/accessibility controls, streaming music/ambience, short SFX playback, fades/crossfades/ducking, and optional simple 2D pan/attenuation.

Gameplay emits tick-stamped semantic audio cues. Audio device timing never feeds back into simulation.

Headless uses a null audio backend and requires no physical device.

Source audio is normalized/validated by tooling and packaged into runtime banks/streams. Final codecs/bitrates are benchmark/quality decisions.
