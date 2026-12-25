# Tooling Architecture

Python is the preferred development automation language but never a required released-game runtime. Tools cover scaffolding/Russian Doll, asset import/build, content authoring/validation, generation previews, seed replay/diffs, progression/difficulty/economy simulation, save inspection/migration/recovery, deterministic replay, profiling, fuzz/soak/benchmark orchestration, localization/accessibility audits, Steam deployment, liveops/admin, security/license/dependency audit, packaging, and release.

Tool output must be reproducible where required and should emit evidence rather than undocumented console-only claims.
