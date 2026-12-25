---
russian_doll:
  document_id: DOC-64A4877DA331
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/animation_standard.md
---
# Animation Standard

Animations are data-driven sequences referencing stable sprite-frame IDs.

Gameplay-relevant events such as hit-active windows/projectile spawn/invulnerability transitions are tied to simulation ticks or explicit simulation events. Presentation-only loops may use presentation time but never determine gameplay outcomes.

Simulation-bound frame durations are integer tick counts.

Metadata includes stable animation ID, frames, durations, loop mode, pivots/attachments, optional event markers, direction/variant tags and fallback behavior.

Validation checks references, nonzero bounded duration, attachment compatibility, event ordering and modular layer compatibility.
