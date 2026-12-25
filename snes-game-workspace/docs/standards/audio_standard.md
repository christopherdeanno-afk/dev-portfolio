---
russian_doll:
  document_id: DOC-CFA5A1FB22D5
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/audio_standard.md
---
# Audio Standard

Retain source audio losslessly/high-quality; pipeline produces compact runtime banks/streams.

Metadata includes stable audio ID, bus/category, loop points, nominal gain, streaming/preload policy, optional priority/concurrency group, provenance/license.

Music/ambience generally stream; short SFX may preload/decode. Codec/bitrate are evidence-driven.

Simulation emits semantic audio cues and never inspects device playback state. Headless/null audio is supported.
