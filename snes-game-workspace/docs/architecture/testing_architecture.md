# Testing Architecture

Testing is a product subsystem. Headless verification is required wherever technically possible.

Layers:
- unit;
- integration;
- end-to-end;
- determinism/golden;
- property/fuzz;
- soak;
- performance;
- migration/recovery;
- security/economy;
- golden rendering/UI;
- replay/regression;
- manual hardware/controller/Deck/accessibility/localization/release QA.

A green claim requires retained evidence under `evidence/` or generated reports; file presence is not proof.

Deterministic fixtures declare seed/IDs and hash/RNG/generator/content/schema versions. Historical expected hashes are preserved rather than silently rewritten when a new version intentionally changes output.

First Rust implementation must prove pinned/locked build, headless/no-SDL execution, exact ticks, repeated deterministic state hash, controlled shutdown/errors and test integration before gameplay work.
