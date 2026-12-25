---
russian_doll:
  document_id: DOC-5551C7403495
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/logging_standard.md
---
# Logging Standard

Structured logs use stable category/event names and severity.

Include where useful: build/version/platform, simulation tick, privacy-safe save/artifact IDs, generator/content/schema versions, dungeon/floor identity, error code/category, performance metrics.

Never log auth tokens, secrets, payment data or unnecessary personal data.

Simulation cannot branch on whether logging is enabled. High-volume tracing is development/debug and removable/disabled in player builds.
